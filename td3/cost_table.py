"""TD 3, Step 1 (Pair A): configuration table with two cost columns.

Run from the repository root:
    python td3/cost_table.py
Writes td3/configuration-comparison.csv and prints a summary.

Inputs (read only):
    td1/traces-td1.csv               TD 1 traces, 101 lines, 100 cells
    td1/reference-td1.csv            reference values (also carried in the traces)
    td2/A-quorum/vote_k_sur_n.py     our TD 2 vote, run as is
    td3/traces-day-model.csv         day model traces (optional until 13:30 files are copied)
    td3/day-prices.csv               day prices (optional; overrides PRICES below when present)

Rules applied (methode-cout-en, enonce-td3-en):
    - cost of one call = (input_tokens x input_price + output_tokens x output_price) / 1,000,000
    - USD excluding tax per million tokens, every price dated and sourced
    - output tokens counted once: Groq includes reasoning in tokens_completion,
      so tokens_reasoning is information only and is NOT added
    - every attempt counts in the cost, retries and access failures included;
      the last attempt of a cell settles the verdict
    - a missing price or counter is N/A, never 0; a partly costed configuration
      gets a total of N/A, its coverage and a labelled known subtotal
    - per-question cost divides by the 20 questions, not by the answers returned
    - real spend is a separate column, never added to the API equivalent
"""
import csv
import os
import sys
import textwrap
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TRACES = os.path.join(ROOT, "td1", "traces-td1.csv")
VOTE_FILE = os.path.join(ROOT, "td2", "A-quorum", "vote_k_sur_n.py")
DAY_TRACES = os.path.join(ROOT, "td3", "traces-day-model.csv")
DAY_PRICES = os.path.join(ROOT, "td3", "day-prices.csv")
OUT = os.path.join(ROOT, "td3", "configuration-comparison.csv")

N_QUESTIONS = 20
CASES = [f"C{i:02d}" for i in range(1, 21)]

M120 = "openai/gpt-oss-120b"
M20 = "openai/gpt-oss-20b"
QWEN = "qwen/qwen3.8-27b"
COHERE = "cohere/north-mini-code:free"
DOTS = "dots-studio/dots-3-note-preview:free"

# Groq Developer prices, checked on https://console.groq.com/docs/models on
# 2026-10-05, as recorded in the kit's methode-cout-en (Step 2).
# None = no documented paid route of the exact same model -> N/A.
SRC_GROQ = "Groq Developer price list, console.groq.com/docs/models, via kit methode-cout-en"
SRC_NONE = "no paid route of the exact same model documented (OpenRouter catalogue, 2026-10-14)"
PRICES = {
    M120: (0.15, 0.60, "2026-10-05", SRC_GROQ),
    M20: (0.075, 0.30, "2026-10-05", SRC_GROQ),
    QWEN: (0.80, 4.00, "2026-10-05", SRC_GROQ),
    COHERE: (None, None, "2026-10-14", SRC_NONE),
    DOTS: (None, None, "2026-10-14", SRC_NONE),
}

# Real spend. Zero only with evidence of the free plan used (source and date).
# Set REAL_SPEND_EVIDENCE once the free plans are confirmed; until then N/A.
REAL_SPEND_EVIDENCE = None  # e.g. "Groq Free plan seen in console on 2026-12-11; OpenRouter :free routes"

# Families, from td2/C-routing/routing-rule-td2.md
FAMILY = {}
for c in ["C01", "C04", "C05", "C06", "C07", "C20"]:
    FAMILY[c] = "F1"
for c in ["C03", "C12", "C13", "C14"]:
    FAMILY[c] = "F3"
for c in ["C02", "C08", "C09", "C11"]:
    FAMILY[c] = "F2"
FAMILY["C10"] = "F2b"
for c in ["C15", "C16", "C17", "C18", "C19"]:
    FAMILY[c] = "combo"


# ---------------------------------------------------------------- loading
def load_traces(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def load_day_prices(path):
    """Merge day prices if the file exists. Expected columns are read loosely."""
    if not os.path.exists(path):
        return
    def col(cols, *words, avoid=()):
        for c in cols:
            lc = c.lower()
            if any(w in lc for w in words) and not any(a in lc for a in avoid):
                return c
        return None

    def num(v):
        try:
            return float((v or "").strip())
        except ValueError:
            return None  # empty, N/A or text: no price -> N/A

    loaded = 0
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        cols = [c for c in reader.fieldnames or [] if c]
        c_model = col(cols, "model")
        c_in = col(cols, "input", avoid=("kit", "old", "previous"))
        c_out = col(cols, "output", avoid=("kit", "old", "previous"))
        c_date = col(cols, "date", "checked")
        c_src = col(cols, "source", "url")
        if not (c_model and c_in and c_out):
            sys.exit(f"day-prices.csv: columns not recognised {cols}; adapt load_day_prices")
        for row in reader:
            model = (row.get(c_model) or "").strip()
            if not model:
                continue
            date = (row.get(c_date) or "").strip() if c_date else ""
            src = (row.get(c_src) or "").strip() if c_src else ""
            PRICES[model] = (num(row.get(c_in)), num(row.get(c_out)),
                             date or "N/A", src or "td3/day-prices.csv")
            loaded += 1
    if not loaded:
        sys.exit("day-prices.csv: no price line read; adapt load_day_prices")
    print(f"Day prices loaded from td3/day-prices.csv ({loaded} models):")
    for m, (pin, pout, d, _) in PRICES.items():
        print(f"  {m:45} in {pin if pin is not None else 'N/A':>6}  out {pout if pout is not None else 'N/A':>6}  date {d}")
    print()


def load_vote():
    """Load vote_k_sur_n from the TD 2 file (a method body) without changing it."""
    with open(VOTE_FILE, encoding="utf-8") as f:
        code = textwrap.dedent(f.read())
    ns = {}
    exec(compile(code, VOTE_FILE, "exec"), ns)
    fn = ns["vote_k_sur_n"]
    return lambda proposals, k: fn(None, proposals, k)


# ---------------------------------------------------------------- per-cell view
class Bench:
    def __init__(self, rows):
        self.attempts = defaultdict(list)  # (model, case) -> all attempts in file order
        for r in rows:
            self.attempts[(r["model_requested"], r["case_id"])].append(r)
        self.reference = {}
        for r in rows:
            if r.get("reference"):
                self.reference[r["case_id"]] = r["reference"]

    def last(self, model, case):
        return self.attempts[(model, case)][-1]

    def value(self, model, case):
        """Value of the last attempt, or None when no value was returned."""
        v = self.last(model, case).get("value", "")
        return int(v) if v not in ("", None) else None

    def proposal(self, model, case):
        r = self.last(model, case)
        v = self.value(model, case)
        return {"provider": r["provider"], "model_requested": model,
                "value": v, "verdict": "executed" if v is not None else "error"}


def call_cost(row):
    """API-equivalent cost of one attempt, or None (N/A)."""
    pin, pout, _, _ = PRICES.get(row["model_requested"], (None, None, None, None))
    tin, tout = row.get("tokens_prompt", ""), row.get("tokens_completion", "")
    if pin is None or pout is None or tin == "" or tout == "":
        return None
    return (int(tin) * pin + int(tout) * pout) / 1_000_000


# ---------------------------------------------------------------- one configuration
class Config:
    def __init__(self, name, panel, threshold, nature, trace_file, limitations=""):
        self.name, self.panel, self.threshold = name, panel, threshold
        self.nature, self.trace_file, self.limitations = nature, trace_file, limitations
        self.calls = []            # every attempt consumed
        self.outcome = {}          # case -> correct / incorrect / abstention
        self.elapsed_ms = 0.0

    def consume(self, bench, models, case):
        """Count every attempt of these models on this case; latency = slowest member."""
        slowest = 0.0
        for m in models:
            for r in bench.attempts[(m, case)]:
                self.calls.append(r)
            member = sum(float(r["latency_ms"] or 0) for r in bench.attempts[(m, case)])
            slowest = max(slowest, member)
        self.elapsed_ms += slowest

    def judge(self, case, value, reference):
        if value is None:
            self.outcome[case] = "abstention"
        elif str(value) == str(reference):
            self.outcome[case] = "correct"
        else:
            self.outcome[case] = "incorrect"

    def row(self):
        n = lambda o: sum(1 for v in self.outcome.values() if v == o)
        correct, incorrect, abst = n("correct"), n("incorrect"), n("abstention")
        assert correct + incorrect + abst == N_QUESTIONS, self.name

        access_failures = sum(1 for r in self.calls if r.get("http_status") != "200")
        known_usage = [r for r in self.calls if r.get("tokens_prompt") and r.get("tokens_completion")]
        costs = [call_cost(r) for r in self.calls]
        costed = [c for c in costs if c is not None]
        tin = sum(int(r["tokens_prompt"]) for r in known_usage)
        tout = sum(int(r["tokens_completion"]) for r in known_usage)

        # An access failure without tokens consumed no billable token: it does not block the total.
        blocking = [r for r, c in zip(self.calls, costs)
                    if c is None and r.get("http_status") == "200"]
        subtotal = sum(costed)
        if blocking:
            total, per_q = "N/A", "N/A"
            missing = sorted({r["model_requested"] for r in blocking})
            cov = f"{len(costed)}/{len(self.calls)} attempts costed; missing price for {', '.join(missing)}"
            known = f"{subtotal:.8f}"
        else:
            total, per_q = f"{subtotal:.8f}", f"{subtotal / N_QUESTIONS:.8f}"
            cov = f"{len(costed)}/{len(self.calls)} attempts costed"
            if access_failures:
                cov += f" ({access_failures} access failure(s) without tokens, cost 0 tokens)"
            known = total

        models = sorted({r["model_requested"] for r in self.calls})
        dates = sorted({PRICES[m][2] for m in models if m in PRICES})
        sources = sorted({PRICES[m][3] for m in models if m in PRICES})
        real = "0" if REAL_SPEND_EVIDENCE else "N/A"
        real_src = REAL_SPEND_EVIDENCE or "free plan not yet evidenced (cost_native empty in traces)"

        return {
            "configuration": self.name,
            "panel": self.panel,
            "threshold": self.threshold,
            "case_ids": "C01-C20",
            "nature": self.nature,
            "questions_submitted": N_QUESTIONS,
            "correct": correct,
            "incorrect": incorrect,
            "abstentions": abst,
            "access_failures": access_failures,
            "attempts": len(self.calls),
            "known_usage_attempts": len(known_usage),
            "costed_attempts": len(costed),
            "input_tokens_known": tin,
            "output_tokens_known": tout,
            "elapsed_seconds": f"{self.elapsed_ms / 1000:.1f}",
            "actual_spend_usd_ex_tax": real,
            "actual_spend_evidence": real_src,
            "api_equivalent_usd_ex_tax": total,
            "api_equivalent_per_question_usd_ex_tax": per_q,
            "known_subtotal_usd_ex_tax": known,
            "coverage": cov,
            "price_date": "; ".join(dates),
            "price_source": "; ".join(sources),
            "trace_file": self.trace_file,
            "limitations": self.limitations,
        }


# ---------------------------------------------------------------- the configurations
def single(bench, model, name, trace_file, nature="real"):
    c = Config(name, model, "1-of-1", nature, trace_file,
               "20 questions of one bench, not a general error rate")
    for case in CASES:
        c.consume(bench, [model], case)
        c.judge(case, bench.value(model, case), bench.reference[case])
    return c


def quorum(bench, vote, panel, k, name, trace_file, nature="real"):
    c = Config(name, " + ".join(panel), f"{k}-of-{len(panel)}", nature, trace_file,
               "abstention is not an error; agreement does not prove the value (see C11)")
    for case in CASES:
        c.consume(bench, panel, case)
        res = vote([bench.proposal(m, case) for m in panel], k)
        c.judge(case, res["value"] if res["consensus"] else None, bench.reference[case])
    return c


def routing(bench, vote):
    """TD 2 routing rule (td2/C-routing/routing-rule-td2.md), internal-dashboard column.

    F1, F3        -> 20B alone, no check
    F2            -> 120B first, 2-of-3 quorum (120B, Cohere, Qwen): the 120B call is the quorum's
    F2b, combos   -> 20B first, then 2-of-3 quorum; abstain if no consensus
    Replayed from TD 1 traces: no availability failure is simulated beyond what the traces show.
    """
    c = Config("TD 2 routing rule (internal dashboard)",
               "F1/F3: 20B; F2: 120B + quorum(120B, Cohere, Qwen); F2b/combos: 20B + quorum",
               "per family", "replay of TD 1 traces", "td1/traces-td1.csv",
               "replays the TD 1 calls; real routing would not repeat calls already made")
    panel = [M120, COHERE, QWEN]
    for case in CASES:
        fam = FAMILY[case]
        if fam in ("F1", "F3"):
            c.consume(bench, [M20], case)
            c.judge(case, bench.value(M20, case), bench.reference[case])
        else:
            models = panel if fam == "F2" else [M20] + panel
            c.consume(bench, models, case)
            res = vote([bench.proposal(m, case) for m in panel], 2)
            c.judge(case, res["value"] if res["consensus"] else None, bench.reference[case])
    return c


def main():
    load_day_prices(DAY_PRICES)
    vote = load_vote()
    bench = Bench(load_traces(TRACES))

    configs = [
        single(bench, M20, "openai/gpt-oss-20b alone", "td1/traces-td1.csv"),
        single(bench, M120, "openai/gpt-oss-120b alone", "td1/traces-td1.csv"),
    ]

    day_model = None
    if os.path.exists(DAY_TRACES):
        day_rows = load_traces(DAY_TRACES)
        day_model = day_rows[0]["model_requested"]
        # Reference values come from the TD 1 bench, never from the day file alone
        for r in day_rows:
            r.setdefault("reference", bench.reference.get(r["case_id"], ""))
        bench_all = Bench(load_traces(TRACES) + day_rows)
        configs.append(single(bench_all, day_model, f"{day_model} alone (day model)",
                              "td3/traces-day-model.csv", nature="replay"))
    else:
        bench_all = bench

    configs.append(quorum(bench, vote, [M120, COHERE, QWEN], 2,
                          "TD 2 quorum 2-of-3", "td1/traces-td1.csv"))
    if day_model:
        # TODO: confirm the day panel in modified-case-en.md / the day statement
        configs.append(quorum(bench_all, vote, [M120, day_model, QWEN], 2,
                              "Day quorum 2-of-3", "td1/traces-td1.csv; td3/traces-day-model.csv",
                              nature="real + replay"))
    configs.append(routing(bench, vote))
    configs.append(quorum(bench, vote, [M120, COHERE, QWEN, M20, DOTS], 3,
                          "Quorum 3-of-5 (optional)", "td1/traces-td1.csv"))

    rows = [c.row() for c in configs]
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    print(f"{'configuration':45} ok  ko  abs att  API eq. total (USD)  per question")
    for r in rows:
        print(f"{r['configuration'][:45]:45} {r['correct']:>2}  {r['incorrect']:>2}  {r['abstentions']:>3} "
              f"{r['attempts']:>3}  {r['api_equivalent_usd_ex_tax']:>18}  {r['api_equivalent_per_question_usd_ex_tax']}")
        if r["api_equivalent_usd_ex_tax"] == "N/A":
            print(f"{'':45} coverage {r['coverage']}; known subtotal {r['known_subtotal_usd_ex_tax']}")
    if not day_model:
        print("\nDay model lines pending: copy td3/traces-day-model.csv and td3/day-prices.csv, then rerun.")
    print(f"\nWritten: {os.path.relpath(OUT, ROOT)}")


if __name__ == "__main__":
    sys.exit(main())
