import sys
sys.path.insert(0, 'app')

from significance_test import load_experiment_data, run_significance_test
from report_writer import write_experiment_report, save_report

print("Step 1: Loading experiment data...")
group_totals, group_conversions = load_experiment_data("data/sample_experiment.csv")

print("Step 2: Running significance test...")
results = run_significance_test(group_totals, group_conversions)
print(f"  P-value: {results['p_value']:.4f}")
print(f"  Significant: {results['significant']}")

print("Step 3: Writing AI report...")
report = write_experiment_report(results)

print("\n--- EXPERIMENT REPORT ---\n")
print(report)

print("\nStep 4: Saving report...")
save_report(report, "reports/experiment_report.txt")
