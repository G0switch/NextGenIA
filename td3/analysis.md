# TD 3 - Analysis (Pair C)

The use case is a revenue figure shown to a customer. We use the [decision's assumptions](decision.md#2-use-case-cost-of-an-error-cost-of-an-abstention) of 50 USD per wrong answer and 5 USD per abstention. The results below use the panels and outcomes in the [configuration table](configuration-comparison.csv).

## Tipping point

Compare the day 2-of-3 quorum (120B, Ling, Qwen in the current table) with the TD 2 2-of-3 quorum (120B, North Mini Code, Qwen). Both have 0 wrong answers out of 20 and a priced subtotal of 0.02867034 USD over 20 questions. The day quorum abstains on 1 of 20, and the TD 2 quorum abstains on 4 of 20.

Let Δ be the day quorum's full API-equivalent call cost per question minus the TD 2 quorum's full call cost per question. Holding the observed rates and the use-case costs fixed, the difference in total cost per question follows from this equation.

```text
Day minus TD 2 = Δ + (0/20 - 0/20) × 50 + (1/20 - 4/20) × 5
               = Δ - 0.75 USD per question
```

**The tipping point is a 0.75 USD call-cost premium per question.** Below it, the day quorum is cheaper. Above it, the TD 2 quorum is cheaper. They tie at the threshold. For this customer report, the priced call costs are equal, and the three avoided abstentions save 15 USD over the 20 questions. The day quorum remains the recommendation if the difference between the unpriced call costs is below 0.75 USD per question. Both full call costs are N/A in the table, so its position relative to the threshold remains undetermined.

The two fully priced single-model rows provide a second check. With the abstention rate at 0 of 20 for both, 20B and 120B tie when the error cost is `(0.00755994 - 0.00408854) / 2 = 0.00173570 USD`. Below that value, 20B is cheaper. Above it, 120B is cheaper. The 50 USD assumption is above the threshold. The customer use case requires a quorum or deterministic check, so the unchecked single-model rows remain diagnostic comparisons.

## Uncertainty at 95%

We use the Wilson score interval for the observed frequency, with `n = 20` and `z = 1.96`. The calculation is in [decision.py](decision.py), and the rounded intervals are in the [decision table](decision-table.csv).

| Configuration | Wrong answers | 95% Wilson interval | Abstentions | 95% Wilson interval |
|---|---:|---:|---:|---:|
| Day 2-of-3 quorum | 0 of 20 | 0.0% to 16.1% | 1 of 20 | 0.9% to 23.6% |
| TD 2 2-of-3 quorum | 0 of 20 | 0.0% to 16.1% | 4 of 20 | 8.1% to 41.6% |
| Optional 3-of-5 quorum | 0 of 20 | 0.0% to 16.1% | 5 of 20 | 11.2% to 46.9% |

At the upper error bound, the day quorum's error component is `0.1611301 × 50 = 8.0565 USD` per question. Keeping its observed abstention rate gives a cost floor of **8.3079 USD per question** (priced calls 0.001433517 + abstentions 0.25 + errors 8.0565). The other two quorums have the same upper error bound, so the 0.75 USD threshold against the TD 2 quorum still holds with observed abstentions.

Using both upper bounds as a stress scenario gives cost floors of **9.2386 USD** for the day quorum, **10.1380 USD** for the TD 2 quorum and **10.4017 USD** for 3-of-5. The day quorum still has the lowest cost floor. Against the TD 2 quorum, it can absorb a call-cost premium of about **0.8994 USD** per question in this scenario. These are separate rate bounds applied together for sensitivity analysis. The full cost comparison still depends on the unpriced calls.

## Reproduce the figures

Run from the repository root in PowerShell after generating [the configuration table](README.md). The command uses the recorded configuration rows and the same Wilson function and cost assumptions as the decision.

```powershell
@'
import csv
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, "td3")
from decision import ABSTENTION_COST, ERROR_COST, N, wilson

with open("td3/configuration-comparison.csv", encoding="utf-8", newline="") as source:
    rows = {row["configuration"]: row for row in csv.DictReader(source)}

day = rows["Day quorum 2-of-3"]
td2 = rows["TD 2 quorum 2-of-3"]
three_of_five = rows["Quorum 3-of-5 (optional)"]
print("Break-even call-cost premium:", (int(td2["abstentions"]) - int(day["abstentions"])) / N * ABSTENTION_COST)

for row in (day, td2, three_of_five):
    wrong_interval = wilson(int(row["incorrect"]))
    abstention_interval = wilson(int(row["abstentions"]))
    priced_calls = float(row["known_subtotal_usd_ex_tax"]) / N
    floor = priced_calls + wrong_interval[1] * ERROR_COST + abstention_interval[1] * ABSTENTION_COST
    print(row["configuration"], wrong_interval, abstention_interval, f"cost floor: {floor:.4f}")
'@ | python -
```

## Limits

- The 20 questions are dependent and come from a single course benchmark. Real traffic was outside the sample. Several share the same exact-age SQL logic, so one bug can affect multiple outcomes. The Wilson intervals are sensitivity inputs for this batch.
- The [reference answers](../td1/reference-td1.csv) exist only on this benchmark. In production, a new question will normally lack a trusted reference. Reviewing abstentions covers missing answers, while a shared wrong answer can still pass a quorum, as illustrated by [C11 and the synthetic vote](../td2/B-consensus/README.md).
- The [day-model traces](traces-day-model.csv) were replayed. A single batch cannot establish a lasting ranking under changing model versions, traffic and access conditions.
- The missing tariffs and the assumed 50 USD and 5 USD business costs limit the comparison. The call-cost threshold shows how much the result can change with those assumptions.
