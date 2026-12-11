"""TD 3, Step 2 (Pair B): total cost per question and decision inputs.

Run from the repository root, after Pair A's table:
    python td3/cost_table.py
    python td3/decision.py
Reads td3/configuration-comparison.csv (Pair A, outcomes from vote_k_sur_n),
writes td3/decision-table.csv and prints the figures used in td3/decision.md.

Total cost per question = call cost per question + (wrong / 20) x error cost
                          + (no answer / 20) x abstention cost
A call cost of N/A gives a total of N/A; the known subtotal / 20 is then a lower bound.
"""
import csv
import os
from math import sqrt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TABLE = os.path.join(ROOT, "td3", "configuration-comparison.csv")
OUT = os.path.join(ROOT, "td3", "decision-table.csv")

USE_CASE = "revenue figure shown to a customer"
ERROR_COST = 50.0       # USD, sub-group hypothesis (decision.md, section 2)
ABSTENTION_COST = 5.0   # USD, sub-group hypothesis (decision.md, section 2)
N = 20


def wilson(x, n=N, z=1.96):
    p = x / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return max(0.0, centre - half), centre + half


def main():
    with open(TABLE, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    out = []
    for r in rows:
        ok, wrong, none = int(r["correct"]), int(r["incorrect"]), int(r["abstentions"])
        assert ok + wrong + none == N, r["configuration"]
        error_part = wrong / N * ERROR_COST
        abst_part = none / N * ABSTENTION_COST
        per_q = r["api_equivalent_per_question_usd_ex_tax"]
        if per_q == "N/A":
            known_q = float(r["known_subtotal_usd_ex_tax"]) / N
            call_s = f"N/A (known subtotal / 20 = {known_q:.8f})"
            total_s = f"N/A (>= {known_q + error_part + abst_part:.4f})"
            lower = known_q + error_part + abst_part
        else:
            call_s = per_q
            lower = float(per_q) + error_part + abst_part
            total_s = f"{lower:.4f}"
        w_lo, w_hi = wilson(wrong)
        a_lo, a_hi = wilson(none)
        out.append({
            "configuration": r["configuration"],
            "correct": ok, "wrong": wrong, "no_answer": none,
            "call_cost_per_question_usd": call_s,
            "error_part_usd": f"{error_part:.4f}",
            "no_answer_part_usd": f"{abst_part:.4f}",
            "total_cost_per_question_usd": total_s,
            "wrong_wilson95": f"[{w_lo:.3f}, {w_hi:.3f}]",
            "no_answer_wilson95": f"[{a_lo:.3f}, {a_hi:.3f}]",
            "total_with_both_wilson_upper_bounds_usd": f"{(lower - error_part - abst_part) + w_hi * ERROR_COST + a_hi * ABSTENTION_COST:.4f}",
            "source_line": f"td3/configuration-comparison.csv, configuration '{r['configuration']}'",
        })
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
        w.writeheader()
        w.writerows(out)

    print(f"Use case: {USE_CASE}; error {ERROR_COST} USD, abstention {ABSTENTION_COST} USD\n")
    for o in out:
        print(f"{o['configuration'][:42]:42} {o['correct']:>2}/{o['wrong']}/{o['no_answer']}  "
              f"call {o['call_cost_per_question_usd']:42} total {o['total_cost_per_question_usd']:22} "
              f"at both upper bounds {o["total_with_both_wilson_upper_bounds_usd"]}")
    print(f"\nWritten: {os.path.relpath(OUT, ROOT)}")


if __name__ == "__main__":
    main()
