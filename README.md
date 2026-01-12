# Data Validation with Great Expectations

A comprehensive data validation framework for PostgreSQL database migration validation using Great Expectations library.

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Project Structure](#project-structure)
- [Validation Areas](#validation-areas)
- [Usage](#usage)
- [Validation Reports](#validation-reports)
- [Customization](#customization)

## 🎯 Overview

This project provides automated data validation and reconciliation for database migrations, specifically validating data migration between source (`customer_legacy`) and target (`customer_new`) PostgreSQL tables. It combines custom reconciliation checks with Great Expectations framework for comprehensive data quality assurance.

## ✨ Features

### 1. **Database Connection**
- PostgreSQL datasource integration
- SQLAlchemy connection management
- Table asset registration
- Batch definition management

### 2. **Statistical Analysis**
- Age mean calculation for source and target tables
- Statistical comparison between datasets
- Aggregate metrics computation

### 3. **Comprehensive Reconciliation Checks**

#### 3.1 Row Count Reconciliation
- Compares total row counts between source and target
- Identifies missing or extra records
- Pass/Fail status reporting

#### 3.2 Key Reconciliation
- Validates unique customer_id integrity
- Detects missing keys in target
- Identifies extra keys in target
- Ensures complete data migration

#### 3.3 Aggregate Reconciliation
- Age sum comparison (ensures no data corruption)
- Unique email count validation
- Statistical integrity checks

#### 3.4 Duplicate Detection
- Identifies duplicate customer_ids in both tables
- Data quality warning system
- Uniqueness constraint validation

#### 3.5 Null Value Reconciliation
- Compares null counts across critical columns (email, age)
- Data completeness validation
- Missing data tracking

#### 3.6 Conditional Row Counts
- Active customer count validation
- Filtered subset reconciliation

### 4. **Great Expectations Validation Suite**

#### Schema Validation
- `ExpectTableColumnsToMatchOrderedList` - Validates column structure and order
- Ensures schema consistency between environments

#### Data Quality Expectations

**Row-Level Validation:**
- `ExpectTableRowCountToEqual` - Exact row count matching
- `ExpectTableRowCountToBeBetween` - Row count range validation

**Column-Level Validation:**
- `ExpectColumnValuesToNotBeNull` - Null constraint validation (email column)
- `ExpectColumnValuesToBeBetween` - Range validation (age: 0-120)
- `ExpectColumnValuesToBeInSet` - Categorical validation (country values)
- `ExpectColumnMeanToBeBetween` - Statistical validation (age mean ±5)

### 5. **Validation Execution**
- Validation definitions for source and target tables
- Checkpoint-based execution
- Automated result aggregation

### 6. **Reporting & Visualization**
- Comprehensive console output
- Data Docs HTML reports
- Interactive validation results
- Automatic browser launch for report viewing

## 📦 Prerequisites

- Python 3.8+
- PostgreSQL database
- Required Python packages:
  - `great_expectations >= 1.10.0`
  - `pandas`
  - `sqlalchemy`
  - `psycopg2-binary`

## 🚀 Installation

1. **Install Python packages:**
```bash
pip install great-expectations pandas sqlalchemy psycopg2-binary
```

2. **Configure database connection:**
Edit the connection string in `db_validator.py`:
```python
PG_CONN = "postgresql+psycopg2://username:password@host:port/database"
```

3. **Ensure database tables exist:**
- Source table: `customer_legacy`
- Target table: `customer_new`

## 📁 Project Structure

```
great_expectation/
├── db_validator.py          # Main validation script
├── data_validation.py       # General-purpose validation module
├── README.md                # This file
├── uncommitted/             # Great Expectations artifacts (generated)
│   └── data_docs/          # HTML validation reports
└── great_expectations.yml   # GE configuration (auto-generated)
```

## 🔍 Validation Areas

### 1. **Data Migration Reconciliation**
Ensures data integrity during migration:
- ✅ All source records migrated to target
- ✅ No data loss or duplication
- ✅ Aggregate metrics match
- ✅ Key integrity preserved

### 2. **Data Quality Validation**
Ensures data meets business rules:
- ✅ Email addresses are not null
- ✅ Age values within valid range (0-120)
- ✅ Country values from approved list
- ✅ Statistical distributions preserved (mean age ±5)

### 3. **Schema Validation**
Ensures structural consistency:
- ✅ Column names and order match expectations
- ✅ Source schema: `[customer_id, name, age, country, email, signup_date, is_active]`
- ✅ Target schema: `[customer_id, full_name, age, country, email, created_at, is_active]`

### 4. **Completeness Checks**
Ensures no data gaps:
- ✅ No null values in critical columns
- ✅ All expected records present
- ✅ No unexpected records

### 5. **Consistency Checks**
Ensures data relationships intact:
- ✅ Unique identifiers preserved
- ✅ Referential integrity maintained
- ✅ Business rules enforced

## 💻 Usage

### Run Complete Validation

```bash
python db_validator.py
```

### Output Sections

**1. Statistical Summary:**
```
Source table age mean: 35.5
Target table age mean: 35.5
Mean difference: 0.00
```

**2. Reconciliation Report:**
```
============================================================
RECONCILIATION CHECKS
============================================================

1. ROW COUNT CHECK:
   Source rows: 1000
   Target rows: 1000
   Difference: 0
   Status: ✓ PASS

2. KEY RECONCILIATION (customer_id):
   Source unique keys: 1000
   Target unique keys: 1000
   Missing in target: 0
   Extra in target: 0
   Status: ✓ PASS

[... additional checks ...]

OVERALL RECONCILIATION: ✓✓✓ ALL CHECKS PASSED ✓✓✓
============================================================
```

**3. Great Expectations Validation Results:**
```
Validation succeeded!
```

**4. Data Docs:**
- Automatically opens in browser
- Interactive HTML reports
- Detailed expectation results
- Historical validation tracking

## 📊 Validation Reports

### Console Report
Real-time validation status with pass/fail indicators for:
- Row count checks
- Key reconciliation
- Aggregate validation
- Duplicate detection
- Null value analysis

### Data Docs (HTML)
Located in `uncommitted/data_docs/local_site/`:
- **Overview page:** Summary of all validations
- **Expectation suites:** Detailed expectation definitions
- **Validation results:** Individual expectation outcomes
- **Data profiling:** Column statistics and distributions
- **Historical runs:** Trend analysis over time

## 🔧 Customization

### Adding New Expectations

```python
# Add to the suite section in db_validator.py
suite.add_expectation(
    gx.expectations.ExpectColumnValuesToMatchRegex(
        column="email",
        regex=r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    )
)
```

### Adding Custom Reconciliation Checks

```python
# Add to reconciliation section
custom_check_query = """
    SELECT 
        (SELECT SUM(amount) FROM customer_legacy) as src_total,
        (SELECT SUM(amount) FROM customer_new) as tgt_total
"""
custom_check = pd.read_sql(custom_check_query, create_engine(PG_CONN))
```

### Modifying Validation Thresholds

```python
# Age mean tolerance
suite.add_expectation(
    gx.expectations.ExpectColumnMeanToBeBetween(
        column="age",
        min_value=src_mean - 10,  # Changed from 5 to 10
        max_value=src_mean + 10
    )
)
```

### Changing Country Value Set

```python
suite.add_expectation(
    gx.expectations.ExpectColumnValuesToBeInSet(
        column="country",
        value_set=["USA", "UK", "CANADA", "AUSTRALIA"]  # Update as needed
    )
)
```

## 📈 Best Practices

1. **Run validations after each migration**
2. **Review Data Docs regularly** for trend analysis
3. **Archive validation results** for audit trails
4. **Update expectations** as business rules change
5. **Monitor reconciliation failures** closely
6. **Version control** your expectation suites
7. **Document custom expectations** and their purpose

## 🐛 Troubleshooting

### Common Issues

**Issue:** `ModuleNotFoundError: No module named 'great_expectations'`
**Solution:** Install Great Expectations: `pip install great-expectations`

**Issue:** Database connection errors
**Solution:** Verify connection string, credentials, and network access

**Issue:** Table not found errors
**Solution:** Ensure table names match exactly (case-sensitive)

**Issue:** Row condition not supported
**Solution:** Row conditions don't work with SqlAlchemy execution engine; use direct SQL queries in reconciliation section instead

## 📝 Validation Checklist

Before migration sign-off, verify:
- [ ] Row counts match
- [ ] All keys reconciled
- [ ] No duplicates detected
- [ ] Null counts acceptable
- [ ] Aggregate metrics aligned
- [ ] Schema structure correct
- [ ] All expectations passed
- [ ] Data Docs reviewed

## 🤝 Contributing

To extend this validation framework:
1. Add new expectations to the suite
2. Expand reconciliation checks
3. Update documentation
4. Test with sample data
5. Review Data Docs output

## 📄 License

This project is provided as-is for data validation purposes.

## 📞 Support

For issues or questions:
- Review Great Expectations documentation: https://docs.greatexpectations.io/
- Check validation logs in Data Docs
- Examine console output for specific errors

---

**Last Updated:** January 12, 2026  
**Great Expectations Version:** 1.10.0  
**Python Version:** 3.11+
