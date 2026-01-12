import great_expectations as gx
from great_expectations.checkpoint import Checkpoint
from great_expectations.core.validation_definition import ValidationDefinition

# ----------------------------------
# 1) Create Data Context
# ----------------------------------
context = gx.get_context()
#context.data_sources.list();
# ----------------------------------
# 2) Register Postgres Datasource
# ----------------------------------
PG_CONN = "postgresql+psycopg2://postgres:postgres@localhost:5432/customer_profile"

pg = context.data_sources.add_postgres(
    name="postgres_db",
    connection_string=PG_CONN
)

# ----------------------------------
# 3) Reference Tables as Assets/Batches
# ----------------------------------
# Source table
src_asset = pg.add_table_asset(
    name="source_customer",
    table_name="customer_legacy"
)
src_batch_def = src_asset.add_batch_definition_whole_table("src_batch_def")

# Target table
tgt_asset = pg.add_table_asset(
    name="target_customer",
    table_name="customer_new"
)
tgt_batch_def = tgt_asset.add_batch_definition_whole_table("tgt_batch_def")

# ----------------------------------
# 3.1) Calculate source table statistics
# ----------------------------------
# Query database directly to calculate mean
import pandas as pd
from sqlalchemy import create_engine

engine = create_engine(PG_CONN)

# Get source table mean
src_query = "SELECT AVG(age) as mean_age FROM customer_legacy"
src_mean = pd.read_sql(src_query, engine)['mean_age'][0]
print(f"Source table age mean: {src_mean}")

# Get target table mean
tgt_query = "SELECT AVG(age) as mean_age FROM customer_new"
tgt_mean = pd.read_sql(tgt_query, engine)['mean_age'][0]
print(f"Target table age mean: {tgt_mean}")
print(f"Mean difference: {abs(tgt_mean - src_mean):.2f}")

engine.dispose()

# ----------------------------------
# 3.2) RECONCILIATION CHECKS
# ----------------------------------
print("\n" + "="*60)
print("RECONCILIATION CHECKS")
print("="*60)

# 1. Row Count Reconciliation
src_count_query = "SELECT COUNT(*) as row_count FROM customer_legacy"
tgt_count_query = "SELECT COUNT(*) as row_count FROM customer_new"

src_count = pd.read_sql(src_count_query, create_engine(PG_CONN))['row_count'][0]
tgt_count = pd.read_sql(tgt_count_query, create_engine(PG_CONN))['row_count'][0]

print(f"\n1. ROW COUNT CHECK:")
print(f"   Source rows: {src_count}")
print(f"   Target rows: {tgt_count}")
print(f"   Difference: {tgt_count - src_count}")
print(f"   Status: {'✓ PASS' if src_count == tgt_count else '✗ FAIL'}")

# 2. Key Reconciliation (Check if all customer_ids exist in both tables)
key_recon_query = """
    SELECT 
        (SELECT COUNT(DISTINCT customer_id) FROM customer_legacy) as src_unique_keys,
        (SELECT COUNT(DISTINCT customer_id) FROM customer_new) as tgt_unique_keys,
        (SELECT COUNT(*) FROM customer_legacy l 
         WHERE NOT EXISTS (SELECT 1 FROM customer_new t WHERE t.customer_id = l.customer_id)) as missing_in_target,
        (SELECT COUNT(*) FROM customer_new t 
         WHERE NOT EXISTS (SELECT 1 FROM customer_legacy l WHERE l.customer_id = t.customer_id)) as extra_in_target
"""
key_recon = pd.read_sql(key_recon_query, create_engine(PG_CONN))

print(f"\n2. KEY RECONCILIATION (customer_id):")
print(f"   Source unique keys: {key_recon['src_unique_keys'][0]}")
print(f"   Target unique keys: {key_recon['tgt_unique_keys'][0]}")
print(f"   Missing in target: {key_recon['missing_in_target'][0]}")
print(f"   Extra in target: {key_recon['extra_in_target'][0]}")
keys_match = key_recon['missing_in_target'][0] == 0 and key_recon['extra_in_target'][0] == 0
print(f"   Status: {'✓ PASS' if keys_match else '✗ FAIL'}")

# 3. Aggregate Reconciliation (Sum and Count for numeric columns)
agg_recon_query = """
    SELECT 
        (SELECT SUM(age) FROM customer_legacy) as src_age_sum,
        (SELECT SUM(age) FROM customer_new) as tgt_age_sum,
        (SELECT COUNT(DISTINCT email) FROM customer_legacy) as src_unique_emails,
        (SELECT COUNT(DISTINCT email) FROM customer_new) as tgt_unique_emails
"""
agg_recon = pd.read_sql(agg_recon_query, create_engine(PG_CONN))

print(f"\n3. AGGREGATE RECONCILIATION:")
print(f"   Age Sum - Source: {agg_recon['src_age_sum'][0]}, Target: {agg_recon['tgt_age_sum'][0]}")
age_sum_match = agg_recon['src_age_sum'][0] == agg_recon['tgt_age_sum'][0]
print(f"   Age Sum Status: {'✓ PASS' if age_sum_match else '✗ FAIL'}")
print(f"   Unique Emails - Source: {agg_recon['src_unique_emails'][0]}, Target: {agg_recon['tgt_unique_emails'][0]}")
email_match = agg_recon['src_unique_emails'][0] == agg_recon['tgt_unique_emails'][0]
print(f"   Email Status: {'✓ PASS' if email_match else '✗ FAIL'}")

# 4. Duplicate Check
dup_check_query = """
    SELECT 
        (SELECT COUNT(*) - COUNT(DISTINCT customer_id) FROM customer_legacy) as src_duplicates,
        (SELECT COUNT(*) - COUNT(DISTINCT customer_id) FROM customer_new) as tgt_duplicates
"""
dup_check = pd.read_sql(dup_check_query, create_engine(PG_CONN))

print(f"\n4. DUPLICATE CHECK:")
print(f"   Source duplicates: {dup_check['src_duplicates'][0]}")
print(f"   Target duplicates: {dup_check['tgt_duplicates'][0]}")
no_dups = dup_check['src_duplicates'][0] == 0 and dup_check['tgt_duplicates'][0] == 0
print(f"   Status: {'✓ PASS' if no_dups else '✗ WARNING'}")

# 5. Null Value Reconciliation
null_recon_query = """
    SELECT 
        (SELECT COUNT(*) FROM customer_legacy WHERE email IS NULL) as src_null_emails,
        (SELECT COUNT(*) FROM customer_new WHERE email IS NULL) as tgt_null_emails,
        (SELECT COUNT(*) FROM customer_legacy WHERE age IS NULL) as src_null_age,
        (SELECT COUNT(*) FROM customer_new WHERE age IS NULL) as tgt_null_age
"""
null_recon = pd.read_sql(null_recon_query, create_engine(PG_CONN))

print(f"\n5. NULL VALUE RECONCILIATION:")
print(f"   Email nulls - Source: {null_recon['src_null_emails'][0]}, Target: {null_recon['tgt_null_emails'][0]}")
print(f"   Age nulls - Source: {null_recon['src_null_age'][0]}, Target: {null_recon['tgt_null_age'][0]}")

# 6. Overall Reconciliation Summary
print(f"\n{'='*60}")
all_checks_pass = (src_count == tgt_count and keys_match and age_sum_match and no_dups)
print(f"OVERALL RECONCILIATION: {'✓✓✓ ALL CHECKS PASSED ✓✓✓' if all_checks_pass else '✗✗✗ SOME CHECKS FAILED ✗✗✗'}")
print(f"{'='*60}\n")

# Calculate conditional row counts
src_active_count_query = "SELECT COUNT(*) as row_count FROM customer_legacy WHERE is_active = true"
src_active_count = pd.read_sql(src_active_count_query, create_engine(PG_CONN))['row_count'][0]
print(f"Source active customer rows: {src_active_count}")

# ----------------------------------
# 4) Build Expectation Suite
# ----------------------------------
suite = context.suites.add(
    gx.core.expectation_suite.ExpectationSuite(
        name="migration_suite"
    )
)

# Row count expectation - target should match source count
suite.add_expectation(
    gx.expectations.ExpectTableRowCountToEqual(
        value=src_count
    )
)

# Row count range (allows small variance)
suite.add_expectation(
    gx.expectations.ExpectTableRowCountToBeBetween(
        min_value=src_count,
        max_value=src_count
    )
)

# Schema expectations
suite.add_expectation(
    gx.expectations.ExpectTableColumnsToMatchOrderedList(
        column_list=["customer_id","name","age","country","email","signup_date","is_active"]
    )
)

suite.add_expectation(
    gx.expectations.ExpectTableColumnsToMatchOrderedList(
        column_list=["customer_id","full_name","age","country","email","created_at","is_active"]
    )
)

# Data quality
suite.add_expectation(
    gx.expectations.ExpectColumnValuesToNotBeNull(
        column="email"
    )
)

suite.add_expectation(
    gx.expectations.ExpectColumnValuesToBeBetween(
        column="age",
        min_value=0,
        max_value=120
    )
)

suite.add_expectation(
    gx.expectations.ExpectColumnValuesToBeInSet(
        column="country",
        value_set=["CHENNAI", "DELHI", "FRANCE"]
    )
)

suite.add_expectation(
    gx.expectations.ExpectColumnMeanToBeBetween(
        column="age",
        min_value=src_mean - 5,
        max_value=src_mean + 5
    )
)

# You can add other column-level expectations here…

# ----------------------------------
# 5) Validation Definitions
# ----------------------------------
# Create validation definitions
validate_source = ValidationDefinition(
    name="validate_source",
    data=src_batch_def,
    suite=suite
)

validate_target = ValidationDefinition(
    name="validate_target",
    data=tgt_batch_def,
    suite=suite
)

# Add validation definitions to context
context.validation_definitions.add(validate_source)
context.validation_definitions.add(validate_target)

# ----------------------------------
# 6) Run Checkpoint
# ----------------------------------
checkpoint = context.checkpoints.add(
    Checkpoint(
        name="migration_checkpoint",
        validation_definitions=[validate_source, validate_target]
    )
)

results = checkpoint.run()

print(results.describe())

# ----------------------------------
# 7) Build and Open Data Docs
# ----------------------------------
print("\nBuilding Data Docs...")
context.build_data_docs()

# Open Data Docs in browser
context.open_data_docs()

print("Data Docs generated and opened in your browser!")
