---
marp: true
paginate: true
---

<!-- TD 3 - three slides. Sources of every slide 3 figure: td3/slide3-sources.md (Step 6). -->

# 1. The models compared

TD 1: 20 revenue questions (C01-C20) on the shop database, 5 free models, temperature 0, same prompt. Each SQL is executed read-only and compared with our checked reference.

| Model (route) | Right | Wrong / no value | Where it fails | Portfolio (index, 28/09/2026) |
|---|---:|---:|---|---|
| openai/gpt-oss-120b (Groq free) | 20 of 20 | 0 | none | G5, index 11.6 |
| openai/gpt-oss-20b (Groq free) | 18 of 20 | 2 | C02, C11: age at a date | G5, index 9 |
| qwen/qwen3.8-27b (Groq free) | 15 of 20 | 5 | C10, C15, C16, C17, C19: combined filters | G5, index 33.7 |
| cohere/north-mini-code:free (OpenRouter) | 12 of 20 | 8 | age family; C08, C18 invalid SQL | not in the portfolio |
| dots-3-note-preview:free (OpenRouter) | 11 of 20 | 9 | age family; C16 SQL rejected | not in the portfolio |
| day model ling-3.0-flash-sante:free (replay) | 18 of 20 | 2 | C18, C19 | not in the portfolio, no paid route |

**Causes of failure:** broken age convention (birth year minus 2026, exact date instead of an interval), invalid or rejected SQL, access (one HTTP 429 on 20B C20, right after a retry). Period and product questions: all models right.

Sources: `td1/traces-td1.csv` (last attempt per cell), `td3/traces-day-model.csv`, `td2/C-routing/routing-rule-td2.md`.

---

# 2. The quorum and the wrong consensus

Our `vote_k_sur_n` (TD 2): a value is kept if at least k models return it; otherwise the quorum **abstains**. An error stays in n and does not vote.

| Quorum | Right | Wrong | No answer |
|---|---:|---:|---:|
| TD 2 2-of-3 (120b, north-mini-code, qwen) | 16 of 20 | 0 | 4 (C10, C15, C16, C17) |
| 3-of-5 (all five) | 15 of 20 | 0 | 5 (+ C11) |
| Day 2-of-3 (120b, ling, qwen) | 19 of 20 | 0 | 1 (C19) |

**Shared wrong value, C11** (revenue of customers aged exactly 25 on 2026-12-01, reference 446,690 cents): north-mini-code and dots both return **0**, for two different SQL bugs (inverted subtraction; exact date instead of an interval). 3-of-5 sees 2 votes for 446,690 and 2 for 0, and abstains. With those two models in a 2-of-3 panel, 0 would have been kept.

**DEMO-VOTE (synthetic):** proposals [0, 0, 100], reference 100: the 2-of-3 keeps **0**. A consensus is an absence of disagreement, not a proof.

**What detects it:** a deterministic check. The delta query finds the 6 customers and 32 orders of C11, and `check_c11_csv.py` recomputes 446,690 from the CSV files alone.

---

# 3. Recommended configuration: a revenue figure shown to a customer

| | |
|---|---|
| Cost of an error | 50 USD (hypothesis: complaint + corrected report, 1 h at 50 USD/h) |
| Cost of an abstention | 5 USD (hypothesis: an analyst runs a checked query, 6 min) |
| Allowed | quorum or deterministic check only: single models excluded |

| Configuration | Wrong | No answer | API equiv. calls / question | Total / question |
|---|---:|---:|---:|---:|
| **Day quorum 2-of-3** | 0 of 20 | 1 of 20 | N/A (known 0.00143) | **N/A (≥ 0.2514 USD)** |
| TD 2 quorum 2-of-3 | 0 of 20 | 4 of 20 | N/A (known 0.00143) | N/A (≥ 1.0014 USD) |
| 3-of-5 | 0 of 20 | 5 of 20 | N/A (known 0.00164) | N/A (≥ 1.2516 USD) |

**Choice: day quorum 2-of-3 (gpt-oss-120b, ling-3.0-flash-sante, qwen3.8-27b). Check: every abstention goes to an analyst who computes the figure with a checked query.**

- Two cost columns: API equivalent N/A (the day model has no paid route; 40 of 60 calls costed, day prices 2026-12-02); real spend N/A (free plans not yet evidenced).
- Still the cheapest quorum at the 95 % Wilson upper bounds (9.24 vs 10.14 and 10.40 USD).
- Limit: 20 questions, one run; a wrong consensus (C11) is not caught by sending abstentions to an analyst.

Sources: `td3/configuration-comparison.csv`, `td3/decision.md`, `td3/decision-table.csv`.
