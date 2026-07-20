import pandas as pd
import os

# Base dataset
input_file = os.path.join(
    os.path.dirname(__file__),
    "..",
    "datasets",
    "state_population_base.csv"
)

df = pd.read_csv(input_file)

rows = []

for _, row in df.iterrows():

    state = row["State"]

    pop2021 = row["Population_2021"]
    pop2026 = row["Population_2026"]

    yearly_increase = (pop2026 - pop2021) / 5

    for year in range(2021, 2026):

        population = round(
            pop2021 + yearly_increase * (year - 2021)
        )

        rows.append({
            "State": state,
            "Year": year,
            "Population": population
        })

population_df = pd.DataFrame(rows)

output_file = os.path.join(
    os.path.dirname(__file__),
    "..",
    "datasets",
    "population_2021_2025.csv"
)

population_df.to_csv(output_file, index=False)

print(population_df.head())

print("\nRows:", len(population_df))

print("\nSaved:", output_file)