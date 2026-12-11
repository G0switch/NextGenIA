# TD 3 - Figure sources for slide 3 (Pair C)

The configuration labels below identify rows in the [configuration table](configuration-comparison.csv) and [decision table](decision-table.csv).

| Figure | Value and unit | Evidence |
|---|---:|---|
| Cost of an error | 50 USD per wrong answer | [Decision, use-case assumptions](decision.md#2-use-case-cost-of-an-error-cost-of-an-abstention). The hypothesis is one hour at 50 USD/hour. |
| Cost of an abstention | 5 USD per abstention | [Decision, use-case assumptions](decision.md#2-use-case-cost-of-an-error-cost-of-an-abstention). The hypothesis is six minutes at 50 USD/hour. |
| Day quorum threshold | 2 votes out of 3 members | [Configuration table](configuration-comparison.csv), `Day quorum 2-of-3`, `panel` and `threshold`. |
| TD 2 quorum threshold | 2 votes out of 3 members | [Configuration table](configuration-comparison.csv), `TD 2 quorum 2-of-3`, `threshold`. |
| Optional quorum threshold | 3 votes out of 5 members | [Configuration table](configuration-comparison.csv), `Quorum 3-of-5 (optional)`, `threshold`. |
| Day quorum wrong answers | 0 of 20 questions | [Configuration table](configuration-comparison.csv), `Day quorum 2-of-3`, `incorrect`. |
| Day quorum abstentions | 1 of 20 questions | [Configuration table](configuration-comparison.csv), `Day quorum 2-of-3`, `abstentions`. See C19 in the [decision](decision.md#1-outcomes-over-the-20-questions). |
| TD 2 quorum wrong answers | 0 of 20 questions | [Configuration table](configuration-comparison.csv), `TD 2 quorum 2-of-3`, `incorrect`. |
| TD 2 quorum abstentions | 4 of 20 questions | [Configuration table](configuration-comparison.csv), `TD 2 quorum 2-of-3`, `abstentions`. |
| Optional quorum wrong answers | 0 of 20 questions | [Configuration table](configuration-comparison.csv), `Quorum 3-of-5 (optional)`, `incorrect`. |
| Optional quorum abstentions | 5 of 20 questions | [Configuration table](configuration-comparison.csv), `Quorum 3-of-5 (optional)`, `abstentions`. |
| Day quorum priced calls | 0.00143 USD per question | [Configuration table](configuration-comparison.csv), `Day quorum 2-of-3`, `known_subtotal_usd_ex_tax` = 0.02867034 USD, divided by 20. See the trace and price inputs below. |
| TD 2 quorum priced calls | 0.00143 USD per question | [Configuration table](configuration-comparison.csv), `TD 2 quorum 2-of-3`, `known_subtotal_usd_ex_tax` = 0.02867034 USD, divided by 20. |
| Optional quorum priced calls | 0.00164 USD per question | [Configuration table](configuration-comparison.csv), `Quorum 3-of-5 (optional)`, `known_subtotal_usd_ex_tax` = 0.03275888 USD, divided by 20. |
| Day quorum total cost floor | 0.2514 USD per question | [Decision table](decision-table.csv), `Day quorum 2-of-3`, `total_cost_per_question_usd`. From the repository root, run `python td3/decision.py`. |
| TD 2 quorum total cost floor | 1.0014 USD per question | [Decision table](decision-table.csv), `TD 2 quorum 2-of-3`, `total_cost_per_question_usd`. Run `python td3/decision.py`. |
| Optional quorum total cost floor | 1.2516 USD per question | [Decision table](decision-table.csv), `Quorum 3-of-5 (optional)`, `total_cost_per_question_usd`. Run `python td3/decision.py`. |
| Day quorum API equivalent and actual spend | Both N/A, USD excluding tax | [Configuration table](configuration-comparison.csv), `Day quorum 2-of-3`, `api_equivalent_usd_ex_tax` and `actual_spend_usd_ex_tax`. |
| Break-even call-cost premium | 0.75 USD per question | [Tipping point](analysis.md#tipping-point) and [reproduction command](analysis.md#reproduce-the-figures). |
| Wilson confidence level | 95% | [Analysis](analysis.md#uncertainty-at-95) and `wilson` in [decision.py](decision.py). |
| Day quorum error interval | 0.0–16.1% | [Decision table](decision-table.csv), `Day quorum 2-of-3`, `wrong_wilson95`. See the [reproduction command](analysis.md#reproduce-the-figures). |
| Day quorum abstention interval | 0.9–23.6% | [Decision table](decision-table.csv), `Day quorum 2-of-3`, `no_answer_wilson95`. See the [reproduction command](analysis.md#reproduce-the-figures). |
| Day quorum stress-scenario cost floor | 9.24 USD per question | [Decision table](decision-table.csv), `Day quorum 2-of-3`, `total_with_both_wilson_upper_bounds_usd`. See the [reproduction command](analysis.md#reproduce-the-figures). |
| TD 2 quorum stress-scenario cost floor | 10.14 USD per question | [Decision table](decision-table.csv), `TD 2 quorum 2-of-3`, `total_with_both_wilson_upper_bounds_usd`. See the [reproduction command](analysis.md#reproduce-the-figures). |
| Optional quorum stress-scenario cost floor | 10.40 USD per question | [Decision table](decision-table.csv), `Quorum 3-of-5 (optional)`, `total_with_both_wilson_upper_bounds_usd`. See the [reproduction command](analysis.md#reproduce-the-figures). |

## Trace and tariff behind the day quorum call subtotal

In [TD 1 traces](../td1/traces-td1.csv), take questions C01–C20 for `openai/gpt-oss-120b` (12,814 prompt and 4,692 completion tokens) and `qwen/qwen3.8-27b` (12,598 prompt and 2,758 completion tokens). The [price rows](day-prices.csv) for these exact models are dated 2026-12-02 and list 0.33/0.71 and 0.80/4.00 USD per million prompt/completion tokens, respectively. Their priced costs are 0.00755994 USD and 0.02111040 USD. The [Ling traces](traces-day-model.csv) for C01–C20 have no exact paid-route price in the price file. The priced subtotal per question is `(0.00755994 + 0.02111040) / 20 = 0.001433517 USD`. From the root, run `python td3/cost_table.py` to regenerate the configuration row.
