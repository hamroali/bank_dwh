import pandas as pd

df = pd.read_csv("data/hmda/hmda_DC_2024.csv", dtype=str, keep_default_na=False)

columns = [
    "activity_year", "lei", "county_code", "action_taken",
    "loan_type", "loan_purpose", "loan_amount", "interest_rate",
    "property_value", "income", "debt_to_income_ratio",
]

print("Qator va ustunlar:", df.shape)
print(df[columns].head(3).T)
print(df["action_taken"].value_counts())

decided = df[df["action_taken"].isin(["1", "2", "3"])]
print("Rad etish ulushi, %:", round((decided["action_taken"] == "3").mean() * 100, 1))

for column in ["loan_amount", "interest_rate", "property_value", "income"]:
    numbers = pd.to_numeric(df[column], errors="coerce")
    print(column, "->", df.loc[numbers.isna(), column].value_counts().to_dict())





