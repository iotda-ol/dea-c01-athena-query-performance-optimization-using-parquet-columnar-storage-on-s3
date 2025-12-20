# Architecture Overview

## 📊 UML Diagrams

For detailed visual representations of the architecture, please refer to our comprehensive **[UML Diagrams](uml/README.md)**:

- **[Component Diagram](uml/component-diagram.puml)** - Shows all system components and their relationships
- **[Sequence Diagram](uml/sequence-diagram.puml)** - Illustrates the complete data flow from ingestion to querying
- **[Deployment Diagram](uml/deployment-diagram.puml)** - Shows the physical deployment in AWS infrastructure
- **[Class Diagram](uml/class-diagram.puml)** - Illustrates the Python scripts object-oriented design

> 💡 **Tip**: See the [UML README](uml/README.md) for instructions on viewing and generating diagram images.

## System Architecture

This solution implements an optimized data pipeline for querying flight metrics using Amazon Athena with Apache Parquet format.

```
┌─────────────────┐
│  Daily CSV      │
│  Flight Data    │
│  (Source)       │
└────────┬────────┘
         │
         │ Python Conversion Script
         │ (csv_to_parquet.py)
         ▼
┌─────────────────┐
│  Parquet Data   │
│  Date-Partitioned│
│  (Optimized)    │
└────────┬────────┘
         │
         │ AWS Glue Data Catalog
         │ (Schema Registry)
         ▼
┌─────────────────┐
│  Amazon Athena  │
│  Query Engine   │
└─────────────────┘
```

> **Note**: For a more detailed component diagram with all AWS services and interactions, see the [Component Diagram](uml/component-diagram.puml).

## Key Components

### 1. Data Storage Layer

#### CSV Data Bucket
- **Purpose**: Store raw flight data in CSV format
- **Structure**: `s3://bucket/flights/date=YYYY-MM-DD/file.csv`
- **Characteristics**:
  - Row-based storage format
  - Text-based, human-readable
  - Larger file sizes
  - Full table scans required for queries

#### Parquet Data Bucket
- **Purpose**: Store optimized flight data in Parquet format
- **Structure**: `s3://bucket/flights/date=YYYY-MM-DD/data.parquet`
- **Characteristics**:
  - Columnar storage format
  - Binary, compressed (Snappy)
  - Smaller file sizes (60-80% reduction typical)
  - Supports column pruning and predicate pushdown

### 2. AWS Glue Data Catalog

#### Database: flight_data
- Central metadata repository
- Schema definitions for both CSV and Parquet tables
- Partition metadata for date-based organization

#### Tables:
- **csv_flights**: Schema for CSV data with LazySimpleSerDe
- **parquet_flights**: Schema for Parquet data with ParquetHiveSerDe

### 3. Conversion Pipeline

The Python-based conversion pipeline (`csv_to_parquet.py`) performs:

1. **Reading**: Fetch CSV files from S3
2. **Optimization**: Convert data types for optimal Parquet storage
3. **Compression**: Apply Snappy compression
4. **Partitioning**: Maintain date-based partitions
5. **Registration**: Update Glue Catalog with new partitions

### 4. Query Engine

Amazon Athena provides:
- Serverless SQL query execution
- Integration with Glue Data Catalog
- Cost-based pricing ($5 per TB scanned)
- Support for both CSV and Parquet formats

## Data Flow

> **Detailed Visualization**: See the [Sequence Diagram](uml/sequence-diagram.puml) for a comprehensive step-by-step visualization of the complete data flow, including performance comparisons between CSV and Parquet queries.

### Ingestion Flow
1. CSV files uploaded to source S3 bucket with date partitions
2. Conversion script triggered (manually or via Lambda)
3. CSV data read and processed
4. Data types optimized for columnar storage
5. Parquet files written with Snappy compression
6. Glue Catalog partitions updated
7. Data ready for querying via Athena

### Query Flow
1. User submits SQL query to Athena
2. Athena reads schema from Glue Catalog
3. Query planner determines which partitions and columns to read
4. For Parquet:
   - Only required columns read (column pruning)
   - Partition filters applied (predicate pushdown)
   - Statistics used for query optimization
5. Results returned to user

## Optimization Techniques

### 1. Columnar Storage (Parquet)
- Data organized by columns rather than rows
- Read only the columns needed for queries
- Better compression ratios per column

### 2. Compression
- Snappy compression algorithm
- Balance between compression ratio and decompression speed
- Typical 60-80% size reduction

### 3. Partitioning
- Date-based partitions enable partition pruning
- Queries with date filters scan only relevant partitions
- Significant reduction in data scanned

### 4. Data Type Optimization
- Use appropriate data types (int32 vs string for numbers)
- Categorical encoding for repetitive strings
- Boolean types instead of string "true"/"false"

### 5. Dictionary Encoding
- Store unique values once with references
- Particularly effective for low-cardinality columns (carrier, origin, destination)
- Reduces storage and improves query performance

## Performance Benefits

### CSV (Baseline)
- **Storage**: 100% (reference)
- **Query Speed**: 100% (reference)
- **Cost per Query**: 100% (reference)

### Parquet (Optimized)
- **Storage**: ~30-40% of CSV size
- **Query Speed**: 2-10x faster depending on query type
- **Cost per Query**: ~10-30% of CSV cost (70-90% savings)

The improvement varies by query pattern:
- **Full table scans**: Moderate improvement (~30-40% cost reduction)
- **Column-selective queries**: High improvement (~70-90% cost reduction)
- **Partition-filtered queries**: Very high improvement (~80-95% cost reduction)

## Security Considerations

### IAM Roles and Policies
- Principle of least privilege
- Separate roles for data processing and querying
- S3 bucket policies restrict access

### Encryption
- S3 server-side encryption (SSE-S3)
- Athena query results encrypted
- Data in transit encrypted (HTTPS/TLS)

### Access Control
- Glue Catalog permissions
- S3 bucket permissions
- Athena workgroup access control

## Scalability

The architecture scales horizontally:
- **Data Volume**: Handles petabyte-scale datasets
- **Query Concurrency**: Athena supports concurrent queries
- **Partition Strategy**: Date-based partitions scale indefinitely
- **Storage Cost**: S3 provides cost-effective storage at any scale

## Cost Optimization

### Storage Costs
- Parquet reduces storage by 60-80%
- S3 Standard storage for active data
- S3 Glacier for archival (not implemented in this demo)

### Query Costs
- Pay only for data scanned
- Parquet reduces scanned data by 70-90%
- Partition pruning further reduces costs
- Column pruning minimizes unnecessary data reads

### Example Cost Calculation
For 1 TB of CSV data:
- **Storage**: CSV = 1 TB, Parquet = ~300 GB (70% reduction)
- **Query scanning 10% of data**:
  - CSV: 100 GB scanned = $0.50
  - Parquet (with column pruning): 10 GB scanned = $0.05 (90% savings)

## Monitoring and Observability

### CloudWatch Metrics
- Query execution times
- Data scanned per query
- Query success/failure rates

### Athena Query History
- Query execution details
- Performance statistics
- Cost tracking

### Glue Catalog Metrics
- Table access patterns
- Partition statistics
- Schema evolution tracking
