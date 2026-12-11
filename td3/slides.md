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

The assumed business costs are **50 USD per error** and **5 USD per abstention**.

| Configuration | Wrong | No answer | Known calls / question | Total / question |
|---|---:|---:|---:|---:|
| **Day quorum 2-of-3** | 0 of 20 | 1 of 20 | 0.00143 USD | N/A (≥ 0.2514 USD) |
| TD 2 quorum 2-of-3 | 0 of 20 | 4 of 20 | 0.00143 USD | N/A (≥ 1.0014 USD) |
| 3-of-5 | 0 of 20 | 5 of 20 | 0.00164 USD | N/A (≥ 1.2516 USD) |

**We recommend the day quorum (120B, Ling, Qwen).** An analyst checks each abstention with a reference query before delivery. API equivalent and actual spend are N/A for this quorum.

- The day quorum remains cheaper than the TD 2 quorum if its calls cost less than **0.75 USD more per question**.
- The **95% Wilson intervals** for the day quorum are **0–16.1%** for errors and **0.9–23.6%** for abstentions. With both rates at their upper bounds, the cost floors are **9.24 / 10.14 / 10.40 USD** in table order.
- The sample covers one benchmark batch. Some tariffs are missing, and a shared wrong answer can pass a quorum.

[Analysis](analysis.md) · [Figure sources](slide3-sources.md)
