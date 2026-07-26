import csv

with open("data/sample_experiment.csv", mode="r") as file:
    reader = csv.DictReader(file)
    for row in reader:
        print(row)