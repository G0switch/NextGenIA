# TD 3 - Configuration and cost comparison

See the [TD 3 report](../reports/td3.md) and the [TD 2 routing work](../td2/C-routing/README.md).

## Files

| File | What it is |
|---|---|
| `day-prices.csv` | prices of the day, as received (Groq prices dated 2026-12-02) |
| `traces-day-model.csv`, `traces-day-model.jsonl` | traces of the day model `inclusionai/ling-3.0-flash-sante:free`, as received (nature `replay`) |
| `modified-case-en.md` | modified case of the day, as received (Step 5) |
| `cost_table.py` | computes the configuration table |
| `configuration-comparison.csv` | Step 1 table, written by `cost_table.py` |

Regenerate the table from the repository root:

```
python td3/cost_table.py
```

Inputs: `td1/traces-td1.csv` (101 lines, 100 cells), the TD 2 vote `td2/A-quorum/vote_k_sur_n.py` (run unchanged), `td3/day-prices.csv` and `td3/traces-day-model.csv`.

## One call computed by hand

Trace line `groq:openai/gpt-oss-120b:C01` in `td1/traces-td1.csv`: `tokens_prompt` = 638, `tokens_completion` = 108, `tokens_reasoning` = 26, `cost_native` empty.
Price: Groq Developer, `openai/gpt-oss-120b`, 0.33 USD input and 0.71 USD output per million tokens, dated 2026-12-02, line 1 of `day-prices.csv` (source https://console.groq.com/docs/models).

```
(638 x 0.33 + 108 x 0.71) / 1,000,000
= (210.54 + 76.68) / 1,000,000
= 0.00028722 USD excluding tax
```

The 26 reasoning tokens are not added: Groq already counts them inside `tokens_completion` (26 < 108 on this line).

## Rules and assumptions

- API-equivalent cost and real spend are two separate columns and are never added.
- Every attempt is counted, retries and access failures included. The last attempt of a cell settles the verdict. The 429 on `openai/gpt-oss-20b` C20 has no tokens, so it consumed no billable token.
- A model without a dated price for the exact same paid route (Cohere, Dots, the day model) is N/A. A configuration that calls it has a total of N/A, its coverage (costed attempts / attempts) and a labelled known subtotal. N/A is never written as 0.
- The cost per question is divided by the 20 questions, not by the answers returned.
- Real spend: N/A until the free plan used is evidenced with a source and a date; `cost_native` is empty in the TD 1 traces.
- The day model lines are a replay: they keep the counters of the original run and are not a consumption of the day.
- Routing rule line: the internal-dashboard column of `td2/C-routing/routing-rule-td2.md`, replayed on the TD 1 traces.
- Day quorum line: panel `openai/gpt-oss-120b` + day model + `qwen/qwen3.8-27b`, 2-of-3 (the day model replaces Cohere). This panel choice is ours; the day files do not fix it.
