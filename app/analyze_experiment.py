import csv

group_totals = {"A": 0, "B": 0}
group_conversions = {"A": 0, "B": 0}

with open("data/sample_experiment.csv", mode="r") as file:
    reader = csv.DictReader(file)
    for row in reader:
        group = row["group"]
        converted = int(row["converted"])

        group_totals[group] += 1
        group_conversions[group] += converted

for group in group_totals:
    total = group_totals[group]
    conversions = group_conversions[group]
    rate = conversions / total
    print(f"Group {group}: {conversions}/{total} converted = {rate:.2%}")