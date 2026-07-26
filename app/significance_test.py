import csv
import math
from scipy import stats

def load_experiment_data(filepath):
    group_totals = {"A": 0, "B": 0}
    group_conversions = {"A": 0, "B": 0}

    with open(filepath, mode="r") as file:
        reader = csv.DictReader(file)
        for row in reader:
            group = row["group"]
            converted = int(row["converted"])
            group_totals[group] += 1
            group_conversions[group] += converted

    return group_totals, group_conversions


def run_significance_test(group_totals, group_conversions):
    total_A = group_totals["A"]
    total_B = group_totals["B"]
    conv_A = group_conversions["A"]
    conv_B = group_conversions["B"]

    rate_A = conv_A / total_A
    rate_B = conv_B / total_B

    pooled = (conv_A + conv_B) / (total_A + total_B)

    standard_error = math.sqrt(
        pooled * (1 - pooled) * (1 / total_A + 1 / total_B)
    )

    z_score = (rate_B - rate_A) / standard_error

    p_value = 2 * (1 - stats.norm.cdf(abs(z_score)))

    return {
        "rate_A": rate_A,
        "rate_B": rate_B,
        "z_score": z_score,
        "p_value": p_value,
        "significant": p_value < 0.05
    }


def print_results(results):
    print(f"Group A conversion rate: {results['rate_A']:.2%}")
    print(f"Group B conversion rate: {results['rate_B']:.2%}")
    print(f"Z-score: {results['z_score']:.4f}")
    print(f"P-value: {results['p_value']:.4f}")
    if results["significant"]:
        print("Result: SIGNIFICANT — Group B is genuinely better (95% confident)")
    else:
        print("Result: NOT SIGNIFICANT — difference could be random chance")


group_totals, group_conversions = load_experiment_data("data/sample_experiment.csv")
results = run_significance_test(group_totals, group_conversions)
print_results(results)