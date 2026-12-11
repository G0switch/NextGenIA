# TD 3, Step 2: outcomes and decision (Pair B)

DIA4-G3 · Pair B · Session 11 December 2026

Every figure on this page is read in Pair A's [configuration table](configuration-comparison.csv) or computed from it by [decision.py](decision.py), which writes [decision-table.csv](decision-table.csv). Pair A's table takes the outcomes from our TD 2 vote `vote_k_sur_n`, run unchanged on the [TD 1 traces](../td1/traces-td1.csv) and the [day model traces](traces-day-model.csv), with the [day prices](day-prices.csv).

```powershell
python td3/cost_table.py
python td3/decision.py
```

## 1. Outcomes over the 20 questions

A single model is right, wrong, or gives no answer. A quorum abstains when no value reaches k votes. Frequencies are written "x of 20".

| Configuration (line of the table) | Correct | Wrong | No answer | Where |
|---|---|---|---|---|
| openai/gpt-oss-20b alone | 18 of 20 | 2 of 20 | 0 of 20 | wrong on C02 and C11; C20 right after one HTTP 429 and a retry |
| openai/gpt-oss-120b alone | 20 of 20 | 0 of 20 | 0 of 20 | |
| ling-3.0-flash-sante:free alone (day model, replay) | 18 of 20 | 2 of 20 | 0 of 20 | wrong on C18 (25290 instead of 62480) and C19 (0 instead of 1990) |
| TD 2 quorum 2-of-3 (120b, north-mini-code, qwen) | 16 of 20 | 0 of 20 | 4 of 20 | abstains on C10, C15, C16, C17 |
| Day quorum 2-of-3 (120b, ling, qwen) | 19 of 20 | 0 of 20 | 1 of 20 | abstains on C19 (120b 1990, qwen 83580, ling 0) |
| TD 2 routing rule (internal-dashboard column) | 16 of 20 | 0 of 20 | 4 of 20 | its quorum abstains on C10, C15, C16, C17 |
| Quorum 3-of-5 (optional) | 15 of 20 | 0 of 20 | 5 of 20 | abstains on C10, C11, C15, C16, C17 |

**What the day quorum shows.** The day model is wrong twice alone, but the day quorum gives no wrong value. On C18, 120b and qwen outvote it (62480, 2 votes). On C19 the three values differ, so the quorum abstains instead of answering. The day model replaces north-mini-code and is right on C10, C15, C16 and C17, where the TD 2 quorum abstained. That brings the abstentions from 4 of 20 down to 1 of 20.

## 2. Use case, cost of an error, cost of an abstention

**Use case: a revenue figure shown to a customer**, for example the revenue line of a customer's monthly report (the kind of figure asked in C01 to C20).

| Item | Value | Origin |
|---|---|---|
| Cost of an error | 50 USD | Sub-group hypothesis, not measured: a wrong figure seen by a customer leads to a complaint, a check and a corrected report, about 1 hour of an account manager at about 50 USD/h. Reputational cost is not included. |
| Cost of an abstention | 5 USD | Sub-group hypothesis, not measured: an analyst computes the figure with a checked query, about 6 minutes at about 50 USD/h. |

## 3. Total cost per question

Total cost per question = call cost per question + (wrong / 20) × 50 + (no answer / 20) × 5.

The call cost per question is Pair A's API-equivalent cost per question (day prices dated 2026-12-02). When it is N/A (a model with no documented paid route: north-mini-code, dots, the day model), the total is N/A. The known subtotal / 20 is then a lower bound, shown in brackets.

| Configuration | Call cost per question (USD) | Error part | No-answer part | Total per question (USD) |
|---|---|---|---|---|
| gpt-oss-20b alone | 0.00020443 | 2/20 × 50 = 5.00 | 0 | **5.0002** |
| gpt-oss-120b alone | 0.00037800 | 0 | 0 | **0.0004** |
| Day model alone | N/A (0 of 20 attempts costed) | 2/20 × 50 = 5.00 | 0 | **N/A** (≥ 5.0000) |
| TD 2 quorum 2-of-3 | N/A (known 0.00143352, 40 of 60 attempts) | 0 | 4/20 × 5 = 1.00 | **N/A** (≥ 1.0014) |
| Day quorum 2-of-3 | N/A (known 0.00143352, 40 of 60 attempts) | 0 | 1/20 × 5 = 0.25 | **N/A** (≥ 0.2514) |
| TD 2 routing rule (dashboard) | N/A (known 0.00099178, 36 of 47 attempts) | 0 | 4/20 × 5 = 1.00 | **N/A** (≥ 1.0010) |
| Quorum 3-of-5 | N/A (known 0.00163794, 60 of 101 attempts) | 0 | 5/20 × 5 = 1.25 | **N/A** (≥ 1.2516) |

Real spend is a separate column of Pair A's table, never added to these totals. It is N/A there until the free plans are evidenced with a source and a date.

The call costs are below a fifth of a cent per question. What separates the configurations is the error part and the no-answer part.

## 4. Decision

**Recommended configuration: the day quorum 2-of-3 (gpt-oss-120b, ling-3.0-flash-sante, qwen3.8-27b).**
**Check: every abstention goes to an analyst, who computes the figure with a checked query before it is shown to the customer.**

1. **Which lines are allowed.** A figure shown to a customer needs a quorum or a deterministic check. The three single-model lines have no check, so they are excluded even though gpt-oss-120b alone is the cheapest line observed (0.0004 USD). The routing line in Pair A's table is the internal-dashboard column of our TD 2 rule. For a customer figure, the same rule asks for more checks (a 2-of-3 quorum on F1 and F3, a reference check on the other families), so it would not cost less.
2. **The cheapest allowed line.** Among the quorums, the day quorum costs at least 0.2514 USD per question, against at least 1.0014 for the TD 2 quorum and at least 1.2516 for 3-of-5. All three give 0 of 20 wrong, so the difference comes from the abstentions: 1 of 20 instead of 4 or 5.
3. **The ranking holds at the upper bounds.** With the 95 % Wilson upper bound for both the wrong answers and the abstentions, the day quorum stays the cheapest quorum (9.24 USD, against 10.14 and 10.40; column `total_with_both_wilson_upper_bounds_usd`).
4. **Why pay about 0.25 USD more than gpt-oss-120b alone.** That extra cost is worth it if the quorum avoids at least one error every 200 questions (0.25 / 50 = 0.5 %). 120b alone made 0 errors out of 20, but 20 questions cannot show that its error rate is below 0.5 %: the Wilson interval for 0 of 20 goes up to 16.1 %. What we did observe is that the quorum stops a model's errors: the day model's 2 errors became 0 wrong values in the day quorum (C18 outvoted, C19 abstained).
5. **The N/A does not change the decision.** The day model has no paid route. As an illustration only, if its calls were priced like qwen3.8-27b, the most expensive day price, they would add about 0.001 USD per question (12958 input and 2527 output tokens over 20 questions, read in the table).

**What the check does not cover.** For a wrong figure to reach the customer, two models must return the same wrong value. That did not happen on these 20 questions, but it can: in the TD 2 3-of-5 vote on C11, north-mini-code and dots both returned the same wrong value 0. Sending abstentions to an analyst does not catch such a wrong consensus. Only a reference check on the accepted values would.

## 5. Limits

- 20 questions from one bench, one run per model: "x of 20" is an observation of this exercise, not a general error rate or a permanent ranking.
- The costs of an error and of an abstention are hypotheses of the sub-group. Pair C's tipping point shows how far they can move before the decision changes.
- The day model lines are replayed traces (nature `replay`) supplied by the instructors, not our own calls.
- The questions are not independent. Many share the "exact age" logic (C02, C08 to C11, C15 to C19), so one bug can hit several of them.
- The day quorum panel is our choice: the day model replaces north-mini-code, the weakest TD 2 member (12 of 20 in TD 1).
