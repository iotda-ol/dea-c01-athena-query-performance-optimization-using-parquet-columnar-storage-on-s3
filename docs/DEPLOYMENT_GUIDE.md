# Deployment Guide

This guide walks you through deploying the Athena query optimization pipeline from scratch.

## Prerequisites

### Required Tools
- AWS CLI (v2.x or later)
- Terraform (v1.0 or later)
- Python 3.8 or later
- Git

### AWS Account Requirements
- Active AWS account
- IAM user with appropriate permissions:
  - S3 (create buckets, read/write objects)
  - AWS Glue (create databases, tables, partitions)
  - Amazon Athena (create workgroups, execute queries)
  - IAM (create roles and policies)
  - CloudWatch (read metrics)

## Step 1: Configure AWS Credentials

```bash
# Configure AWS CLI with your credentials
aws configure

# Verify configuration
aws sts get-caller-identity
```

## Step 2: Clone the Repository

```bash
git clone https://github.com/iotda-ol/dea-c01-athena-query-performance-optimization-using-parquet-columnar-storage-on-s3.git
cd dea-c01-athena-query-performance-optimization-using-parquet-columnar-storage-on-s3
```

## Step 3: Install Python Dependencies

```bash
# Create virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## Step 4: Initialize Terraform

```bash
cd terraform

# Initialize Terraform
terraform init

# Review the plan
terraform plan
```

### Customize Variables (Optional)

Create a `terraform.tfvars` file to customize settings:

```hcl
aws_region   = "us-east-1"
project_name = "athena-parquet-optimization"
environment  = "dev"
```

## Step 5: Deploy Infrastructure

```bash
# Apply Terraform configuration
terraform apply

# Review the changes and type 'yes' to confirm
```

**Expected Resources Created**:
- 3 S3 buckets (CSV data, Parquet data, Athena results)
- 1 Glue database
- 2 Glue tables (CSV and Parquet schemas)
- 1 Athena workgroup
- 1 IAM role with policies

**Note the outputs** - you'll need these values for subsequent steps:
```
csv_bucket_name
parquet_bucket_name
athena_results_bucket_name
glue_database_name
athena_workgroup_name
```

## Step 6: Generate Sample Data

```bash
cd ../scripts

# Generate 7 days of sample flight data
python3 generate_sample_data.py \
  --start-date 2024-01-01 \
  --end-date 2024-01-07 \
  --flights-per-day 1000 \
  --output-dir ../sample-data/flights
```

This creates CSV files in the `sample-data/flights/` directory with date partitions.

## Step 7: Upload CSV Data to S3

```bash
# Get bucket name from Terraform output
CSV_BUCKET=$(cd ../terraform && terraform output -raw csv_bucket_name)

# Upload sample data
aws s3 sync ../sample-data/flights/ s3://${CSV_BUCKET}/flights/
```

Verify upload:
```bash
aws s3 ls s3://${CSV_BUCKET}/flights/ --recursive
```

## Step 8: Add Partitions to CSV Table

```bash
# Get database name from Terraform output
DATABASE=$(cd ../terraform && terraform output -raw glue_database_name)

# Add partitions for each date
for date in 2024-01-01 2024-01-02 2024-01-03 2024-01-04 2024-01-05 2024-01-06 2024-01-07; do
  aws glue create-partition \
    --database-name ${DATABASE} \
    --table-name csv_flights \
    --partition-input "{
      \"Values\": [\"${date}\"],
      \"StorageDescriptor\": {
        \"Location\": \"s3://${CSV_BUCKET}/flights/date=${date}/\",
        \"InputFormat\": \"org.apache.hadoop.mapred.TextInputFormat\",
        \"OutputFormat\": \"org.apache.hadoop.hive.ql.io.HiveIgnoreKeyTextOutputFormat\",
        \"SerdeInfo\": {
          \"SerializationLibrary\": \"org.apache.hadoop.hive.serde2.lazy.LazySimpleSerDe\",
          \"Parameters\": {
            \"field.delim\": \",\",
            \"skip.header.line.count\": \"1\"
          }
        }
      }
    }"
done
```

## Step 9: Convert CSV to Parquet

```bash
# Get bucket names from Terraform
PARQUET_BUCKET=$(cd ../terraform && terraform output -raw parquet_bucket_name)
DATABASE=$(cd ../terraform && terraform output -raw glue_database_name)

# Run conversion
python3 csv_to_parquet.py \
  --csv-bucket ${CSV_BUCKET} \
  --parquet-bucket ${PARQUET_BUCKET} \
  --glue-database ${DATABASE} \
  --region us-east-1
```

This will:
- Read all CSV files from S3
- Convert to Parquet with Snappy compression
- Upload Parquet files maintaining date partitions
- Register partitions in Glue Catalog

## Step 10: Verify Data in Athena

### Using AWS Console:
1. Navigate to Amazon Athena
2. Select your workgroup
3. Choose the database
4. Preview tables:
   ```sql
   SELECT * FROM csv_flights LIMIT 10;
   SELECT * FROM parquet_flights LIMIT 10;
   ```

### Using AWS CLI:
```bash
WORKGROUP=$(cd ../terraform && terraform output -raw athena_workgroup_name)
RESULTS_BUCKET=$(cd ../terraform && terraform output -raw athena_results_bucket_name)

# Query CSV table
aws athena start-query-execution \
  --query-string "SELECT COUNT(*) as count FROM csv_flights" \
  --query-execution-context Database=${DATABASE} \
  --result-configuration OutputLocation=s3://${RESULTS_BUCKET}/cli-results/ \
  --work-group ${WORKGROUP}

# Query Parquet table
aws athena start-query-execution \
  --query-string "SELECT COUNT(*) as count FROM parquet_flights" \
  --query-execution-context Database=${DATABASE} \
  --result-configuration OutputLocation=s3://${RESULTS_BUCKET}/cli-results/ \
  --work-group ${WORKGROUP}
```

## Step 11: Run Performance Comparison

```bash
# Run performance tests
python3 performance_comparison.py \
  --workgroup ${WORKGROUP} \
  --database ${DATABASE} \
  --output-location s3://${RESULTS_BUCKET}/performance-tests/ \
  --region us-east-1 \
  --report-file ../performance_report.json
```

This will:
- Execute identical queries on both CSV and Parquet tables
- Measure execution time and data scanned
- Calculate cost differences
- Generate a detailed JSON report

Review the report:
```bash
cat ../performance_report.json | python3 -m json.tool
```

## Step 12: Review Results

The performance comparison should show:
- **60-80% reduction** in data scanned
- **2-10x improvement** in query speed
- **70-90% cost savings** for typical queries

Example output:
```
Test: Column Pruning Test
CSV Data Scanned: 245 MB
Parquet Data Scanned: 28 MB
Data Scan Reduction: 88.57%

CSV Execution Time: 3.42s
Parquet Execution Time: 1.15s
Time Improvement: 66.37%

CSV Cost: $0.001225
Parquet Cost: $0.000140
Cost Savings: 88.57%
```

## Troubleshooting

### Issue: Terraform Apply Fails

**Solution**: Check IAM permissions and ensure AWS credentials are configured correctly.

```bash
aws sts get-caller-identity
```

### Issue: S3 Bucket Names Already Exist

**Solution**: S3 bucket names are globally unique. Modify `project_name` in `variables.tf`:

```hcl
variable "project_name" {
  default = "athena-parquet-opt-yourname"
}
```

### Issue: Glue Partition Creation Fails

**Solution**: Verify the bucket and database exist:

```bash
aws s3 ls s3://${CSV_BUCKET}/flights/
aws glue get-database --name ${DATABASE}
```

### Issue: Athena Query Fails

**Error**: "HIVE_PARTITION_SCHEMA_MISMATCH"

**Solution**: Ensure CSV files have consistent column structure and header rows.

**Error**: "INSUFFICIENT_PERMISSIONS"

**Solution**: Check IAM roles and S3 bucket policies.

### Issue: Python Script Import Errors

**Solution**: Ensure all dependencies are installed:

```bash
pip install --upgrade -r requirements.txt
```

## Cleanup

To avoid ongoing AWS charges, destroy all resources:

```bash
# Delete S3 objects first (Terraform can't delete non-empty buckets)
aws s3 rm s3://${CSV_BUCKET} --recursive
aws s3 rm s3://${PARQUET_BUCKET} --recursive
aws s3 rm s3://${RESULTS_BUCKET} --recursive

# Destroy Terraform resources
cd terraform
terraform destroy
```

**Note**: Review the plan carefully before confirming destruction.

## Cost Estimation

### Initial Setup (One-time)
- Terraform deployment: Free
- Glue database: Free
- Glue tables: Free

### Ongoing Costs (for 7 days of sample data ~50 MB)
- **S3 Storage**: $0.023/GB/month
  - CSV: 50 MB = $0.001/month
  - Parquet: 20 MB = $0.0005/month
- **Athena Queries**: $5/TB scanned
  - Depends on query frequency
  - Example: 100 queries/month on Parquet = ~$0.10
- **Glue Catalog**: Free for first million objects

**Total estimated monthly cost for demo**: < $1

### Production Scale (1 TB dataset)
- **S3 Storage**: 
  - CSV: 1 TB = $23/month
  - Parquet: 300 GB = $7/month
- **Athena Queries**: 
  - 1000 queries/month on CSV = $5,000
  - 1000 queries/month on Parquet = $500
- **Monthly savings**: ~$4,516

## Next Steps

1. **Automate Conversion**: Set up Lambda function to automatically convert new CSV files
2. **Optimize Queries**: Analyze query patterns and adjust partitioning strategy
3. **Monitoring**: Set up CloudWatch dashboards for query metrics
4. **Cost Alerts**: Configure billing alerts for Athena usage
5. **Schema Evolution**: Plan for adding new columns or data sources

## Additional Resources

- [Amazon Athena Documentation](https://docs.aws.amazon.com/athena/)
- [AWS Glue Documentation](https://docs.aws.amazon.com/glue/)
- [Apache Parquet Documentation](https://parquet.apache.org/docs/)
- [AWS DEA-C01 Exam Guide](https://aws.amazon.com/certification/certified-data-engineer-associate/)
