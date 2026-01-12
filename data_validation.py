import pandas as pd
import great_expectations as gx
from great_expectations.expectations import (
    ExpectTableColumnsToMatchOrderedList,
    ExpectColumnValuesToNotBeNull,
    ExpectColumnValuesToBeBetween,
    ExpectColumnValuesToBeInSet,
    ExpectColumnMeanToBeBetween,
)

# --------------------------------------------
# 1. Load migration datasets
# --------------------------------------------
source_df = pd.read_csv("customer_legacy.csv")
target_df = pd.read_csv("customer_new.csv")

# --------------------------------------------
# 2. Create GX Context
# --------------------------------------------
context = gx.get_context()

ds = context.data_sources.add_pandas("pandas")

source_asset = ds.add_dataframe_asset(name="customer_legacy")
target_asset = ds.add_dataframe_asset(name="customer_new")

source_batch = source_asset.add_batch_definition_whole_dataframe("batch") \
    .get_batch({"dataframe": source_df})

target_batch = target_asset.add_batch_definition_whole_dataframe("batch") \
    .get_batch({"dataframe": target_df})

# --------------------------------------------
# 3. Schema Validation
# --------------------------------------------
print("\nSCHEMA VALIDATION")

print(source_batch.validate(
    ExpectTableColumnsToMatchOrderedList(
        column_list=["customer_id","name","age","country","email","signup_date","is_active"]
    )
)["success"])

print(target_batch.validate(
    ExpectTableColumnsToMatchOrderedList(
        column_list=["customer_id","full_name","age","country","email","created_at","is_active"]
    )
)["success"])

# --------------------------------------------
# 4. Data Quality
# --------------------------------------------
print("\nDATA QUALITY")

print("Email not null:",
      target_batch.validate(
          ExpectColumnValuesToNotBeNull(column="email")
      )["success"])

print("Age valid:",
      target_batch.validate(
          ExpectColumnValuesToBeBetween(column="age", min_value=0, max_value=120)
      )["success"])

print("Country valid:",
      target_batch.validate(
          ExpectColumnValuesToBeInSet(column="country", value_set=["CH","DE","FR"])
      )["success"])

# --------------------------------------------
# 5. Statistical Parity
# --------------------------------------------
print("\nSTATISTICAL PARITY")

src_mean = source_df["age"].mean()
tgt_mean = target_df["age"].mean()

print("Source mean age:", src_mean)
print("Target mean age:", tgt_mean)

print("Mean age stable:",
      target_batch.validate(
          ExpectColumnMeanToBeBetween(
              column="age",
              min_value=src_mean - 5,
              max_value=src_mean + 5
          )
      )["success"])

# --------------------------------------------
# 6. Reconciliation
# --------------------------------------------
print("\nRECONCILIATION")

missing = set(source_df["customer_id"]) - set(target_df["customer_id"])
extra = set(target_df["customer_id"]) - set(source_df["customer_id"])

print("Missing in target:", missing)
print("Extra in target:", extra)

# --------------------------------------------
# 7. Business Rules
# --------------------------------------------
print("\nBUSINESS RULES")

# Rule: Active customers must have email
violations = target_df[
    (target_df["is_active"] == True) &
    (target_df["email"].isna())
]

print("Active customers without email:")
print(violations[["customer_id","full_name","email"]])

# Rule: CH customers must be >= 18
violations2 = target_df[
    (target_df["country"] == "CH") &
    (target_df["age"] < 18)
]

print("\nSwiss customers under 18:")
print(violations2[["customer_id","full_name","age"]])
