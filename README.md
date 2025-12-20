# Athena Query Performance Optimization with Parquet Columnar Storage

[![AWS](https://img.shields.io/badge/AWS-Athena-orange)](https://aws.amazon.com/athena/)
[![Terraform](https://img.shields.io/badge/IaC-Terraform-purple)](https://www.terraform.io/)
[![Python](https://img.shields.io/badge/Python-3.8+-blue)](https://www.python.org/)
[![DEA-C01](https://img.shields.io/badge/Cert-DEA--C01-green)](https://aws.amazon.com/certification/certified-data-engineer-associate/)

This repository demonstrates how to optimize Amazon Athena query performance for airline flight metrics stored in Amazon S3. It converts daily CSV files partitioned by date into Apache Parquet format to enable column pruning and predicate pushdown, achieving **70-90% cost reduction** and **2-10x performance improvement**, aligned with AWS DEA-C01 best practices.

## 🚀 Features

- **Terraform Infrastructure**: Complete IaC for S3 buckets, AWS Glue Data Catalog, and Athena workgroup
- **Python Conversion Pipeline**: Automated CSV to Parquet conversion with date-based partitioning
- **Performance Benchmarking**: Side-by-side comparison of CSV vs Parquet query performance
- **Sample Data Generator**: Create realistic flight metrics data for testing
- **Comprehensive Documentation**: Architecture diagrams, deployment guides, and best practices

## 📊 Performance Improvements

| Metric | CSV (Baseline) | Parquet (Optimized) | Improvement |
|--------|----------------|---------------------|-------------|
| Storage Size | 1.0 GB | 0.3 GB | 70% reduction |
| Data Scanned | 100% | 10-30% | 70-90% reduction |
| Query Speed | 1x | 2-10x | 2-10x faster |
| Query Cost | $5/TB | $0.50/TB | 90% savings |

## 🏗️ Architecture

```
CSV Data (S3) → Python Converter → Parquet Data (S3)
                                          ↓
                                  AWS Glue Catalog
                                          ↓
                                  Amazon Athena
```

**Key Components:**
- **S3 Buckets**: Separate buckets for CSV source data, Parquet optimized data, and query results
- **AWS Glue**: Data Catalog with schema definitions for both formats
- **Python Scripts**: Data generation, conversion, and performance testing
- **Athena**: Serverless query engine with cost-based pricing

### 📊 Detailed Architecture Diagrams

For comprehensive visual representations of the system architecture, see our **[UML Diagrams](docs/uml/README.md)**:

- **[Component Diagram](docs/uml/component-diagram.puml)** - All AWS services, Python scripts, and their interactions
- **[Sequence Diagram](docs/uml/sequence-diagram.puml)** - Complete data flow from CSV ingestion to query execution
- **[Deployment Diagram](docs/uml/deployment-diagram.puml)** - AWS infrastructure deployment topology
- **[Class Diagram](docs/uml/class-diagram.puml)** - Python scripts object-oriented design

> 💡 These professional UML diagrams provide deep insights into the architecture, data flow, deployment, and code structure.

## 📁 Repository Structure

```
├── terraform/              # Infrastructure as Code
│   ├── main.tf            # S3, Glue, Athena, IAM resources
│   ├── variables.tf       # Configuration variables
│   └── outputs.tf         # Resource outputs
├── scripts/               # Python automation scripts
│   ├── csv_to_parquet.py  # Conversion pipeline
│   ├── generate_sample_data.py  # Sample data generator
│   └── performance_comparison.py  # Performance benchmarking
├── docs/                  # Documentation
│   ├── uml/               # UML diagrams (NEW!)
│   │   ├── README.md      # Diagrams overview and usage guide
│   │   ├── component-diagram.puml      # Component architecture
│   │   ├── sequence-diagram.puml       # Data flow sequences
│   │   ├── deployment-diagram.puml     # AWS deployment
│   │   └── class-diagram.puml          # Python class structure
│   ├── ARCHITECTURE.md    # System architecture details
│   ├── DEA_C01_BEST_PRACTICES.md  # AWS best practices
│   └── DEPLOYMENT_GUIDE.md  # Step-by-step deployment
├── requirements.txt       # Python dependencies
└── README.md             # This file
```

## 🚦 Quick Start

### Prerequisites

- AWS Account with appropriate permissions
- AWS CLI configured
- Terraform >= 1.0
- Python >= 3.8

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/iotda-ol/dea-c01-athena-query-performance-optimization-using-parquet-columnar-storage-on-s3.git
   cd dea-c01-athena-query-performance-optimization-using-parquet-columnar-storage-on-s3
   ```

2. **Install Python dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Deploy infrastructure**
   ```bash
   cd terraform
   terraform init
   terraform apply
   ```

4. **Generate sample data**
   ```bash
   cd ../scripts
   python3 generate_sample_data.py --start-date 2024-01-01 --end-date 2024-01-07
   ```

5. **Upload CSV data to S3**
   ```bash
   CSV_BUCKET=$(cd ../terraform && terraform output -raw csv_bucket_name)
   aws s3 sync ../sample-data/flights/ s3://${CSV_BUCKET}/flights/
   ```

6. **Convert to Parquet**
   ```bash
   PARQUET_BUCKET=$(cd ../terraform && terraform output -raw parquet_bucket_name)
   DATABASE=$(cd ../terraform && terraform output -raw glue_database_name)
   python3 csv_to_parquet.py --csv-bucket ${CSV_BUCKET} --parquet-bucket ${PARQUET_BUCKET} --glue-database ${DATABASE}
   ```

7. **Run performance comparison**
   ```bash
   WORKGROUP=$(cd ../terraform && terraform output -raw athena_workgroup_name)
   RESULTS_BUCKET=$(cd ../terraform && terraform output -raw athena_results_bucket_name)
   python3 performance_comparison.py --workgroup ${WORKGROUP} --database ${DATABASE} --output-location s3://${RESULTS_BUCKET}/results/
   ```

## 📖 Documentation

- **[UML Diagrams](docs/uml/README.md)** - Comprehensive visual architecture diagrams (Component, Sequence, Deployment, Class)
- **[Architecture Overview](docs/ARCHITECTURE.md)** - Detailed system architecture and components
- **[DEA-C01 Best Practices](docs/DEA_C01_BEST_PRACTICES.md)** - Why Parquet is the optimal choice
- **[Deployment Guide](docs/DEPLOYMENT_GUIDE.md)** - Complete deployment instructions

## 🎯 Use Cases

This solution is ideal for:

- **Analytics Teams**: Reduce Athena query costs by 70-90%
- **Data Engineers**: Implement DEA-C01 best practices for data lakes
- **Cost Optimization**: Minimize data scanned and storage costs
- **Performance Tuning**: Achieve 2-10x faster query execution
- **Learning**: Hands-on experience with Parquet, Athena, and Glue

## 💡 Key Concepts

### Column Pruning
Parquet's columnar format allows Athena to read only the columns needed for a query, drastically reducing data scanned.

### Predicate Pushdown
Parquet metadata enables Athena to skip entire row groups that don't match filter conditions.

### Compression
Snappy compression reduces storage costs and improves read performance with minimal CPU overhead.

### Partitioning
Date-based partitions enable partition pruning, scanning only relevant data subsets.

## 🧪 Testing

The performance comparison script executes identical queries on both CSV and Parquet tables:

1. Full table scan
2. Column-selective queries
3. Partition-filtered queries
4. Complex aggregations

Results are saved to `performance_report.json` with detailed metrics.

## 💰 Cost Analysis

**Example Scenario**: 1 TB of flight data, 1000 queries/month

| Component | CSV Cost | Parquet Cost | Savings |
|-----------|----------|--------------|---------|
| Storage (monthly) | $23 | $7 | $16 |
| Queries (monthly) | $5,000 | $500 | $4,500 |
| **Total Monthly** | **$5,023** | **$507** | **$4,516** |
| **Annual Savings** | - | - | **$54,192** |

## 🔒 Security

- IAM roles with least privilege access
- S3 server-side encryption (SSE-S3)
- Athena query results encryption
- VPC endpoints for private connectivity (optional)

## 🧹 Cleanup

To avoid ongoing charges:

```bash
# Delete S3 objects
CSV_BUCKET=$(cd ../terraform && terraform output -raw csv_bucket_name)
PARQUET_BUCKET=$(cd ../terraform && terraform output -raw parquet_bucket_name)
RESULTS_BUCKET=$(cd ../terraform && terraform output -raw athena_results_bucket_name)

aws s3 rm s3://${CSV_BUCKET} --recursive
aws s3 rm s3://${PARQUET_BUCKET} --recursive
aws s3 rm s3://${RESULTS_BUCKET} --recursive

# Destroy infrastructure
cd ../terraform
terraform destroy
```

## 📚 Additional Resources

- [Amazon Athena Documentation](https://docs.aws.amazon.com/athena/)
- [AWS Glue Data Catalog](https://docs.aws.amazon.com/glue/latest/dg/catalog-and-crawler.html)
- [Apache Parquet Format](https://parquet.apache.org/docs/)
- [AWS DEA-C01 Certification](https://aws.amazon.com/certification/certified-data-engineer-associate/)

## 🤝 Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

## 📄 License

This project is provided as-is for educational purposes.

## 🙏 Acknowledgments

Built following AWS DEA-C01 best practices for data engineering on AWS.
