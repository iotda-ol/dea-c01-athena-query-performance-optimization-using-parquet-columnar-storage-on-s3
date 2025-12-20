# Component Diagram - Mermaid Format

This is a simplified version of the component diagram that can be rendered directly on GitHub and other Markdown viewers.

```mermaid
graph TB
    subgraph "Storage Layer"
        CSV_BUCKET[S3: CSV Data Bucket<br/>Raw CSV Files<br/>Date Partitioned<br/>~1 GB]
        PARQUET_BUCKET[S3: Parquet Data Bucket<br/>Parquet Files<br/>Snappy Compressed<br/>~300 MB]
        RESULTS_BUCKET[S3: Athena Results Bucket<br/>Query Results<br/>Auto-expire 30 days]
    end
    
    subgraph "Metadata & Catalog Layer"
        GLUE_DB[(AWS Glue<br/>Data Catalog<br/>flight_data)]
        CSV_TABLE[csv_flights Table<br/>LazySimpleSerDe]
        PARQUET_TABLE[parquet_flights Table<br/>ParquetHiveSerDe]
        
        GLUE_DB --> CSV_TABLE
        GLUE_DB --> PARQUET_TABLE
    end
    
    subgraph "Query & Analytics Layer"
        ATHENA[Amazon Athena<br/>Workgroup<br/>SQL Query Engine]
        OPTIMIZER[Query Optimizer<br/>Column Pruning<br/>Predicate Pushdown<br/>Partition Pruning]
        
        ATHENA --> OPTIMIZER
    end
    
    subgraph "Processing Layer"
        GENERATOR[Python Script<br/>generate_sample_data.py<br/>Data Generator]
        CONVERTER[Python Script<br/>csv_to_parquet.py<br/>Converter]
        BENCHMARK[Python Script<br/>performance_comparison.py<br/>Benchmarking]
        LAMBDA[AWS Lambda<br/>Optional Automation]
    end
    
    subgraph "Security & Monitoring"
        IAM[IAM Role<br/>data-processor<br/>S3, Glue, Athena Permissions]
        CLOUDWATCH[CloudWatch<br/>Metrics & Logs<br/>Performance Stats]
        ENCRYPTION[Encryption<br/>SSE-S3]
    end
    
    subgraph "Infrastructure as Code"
        TERRAFORM[Terraform<br/>main.tf, variables.tf, outputs.tf]
    end
    
    %% Data Flow
    GENERATOR -->|Generates| CSV_BUCKET
    CSV_BUCKET -->|Reads| CONVERTER
    CONVERTER -->|Writes| PARQUET_BUCKET
    
    CSV_BUCKET -.->|Registered in| CSV_TABLE
    PARQUET_BUCKET -.->|Registered in| PARQUET_TABLE
    
    CSV_TABLE -->|Queries| ATHENA
    PARQUET_TABLE -->|Queries| ATHENA
    ATHENA -->|Stores results| RESULTS_BUCKET
    
    BENCHMARK -->|Executes queries| ATHENA
    CONVERTER -->|Updates partitions| GLUE_DB
    
    LAMBDA -.->|Triggers| CONVERTER
    
    %% Security
    CONVERTER -.->|Assumes| IAM
    LAMBDA -.->|Uses| IAM
    CSV_BUCKET -.->|Protected by| ENCRYPTION
    PARQUET_BUCKET -.->|Protected by| ENCRYPTION
    RESULTS_BUCKET -.->|Protected by| ENCRYPTION
    
    ATHENA -->|Publishes to| CLOUDWATCH
    BENCHMARK -->|Tracks performance| CLOUDWATCH
    
    %% Infrastructure
    TERRAFORM -.->|Provisions| CSV_BUCKET
    TERRAFORM -.->|Provisions| PARQUET_BUCKET
    TERRAFORM -.->|Provisions| RESULTS_BUCKET
    TERRAFORM -.->|Creates| GLUE_DB
    TERRAFORM -.->|Configures| ATHENA
    TERRAFORM -.->|Creates| IAM
    
    classDef storage fill:#FF9900,stroke:#232F3E,color:#fff
    classDef catalog fill:#945DF2,stroke:#232F3E,color:#fff
    classDef query fill:#945DF2,stroke:#232F3E,color:#fff
    classDef processing fill:#3B48CC,stroke:#232F3E,color:#fff
    classDef security fill:#DD344C,stroke:#232F3E,color:#fff
    classDef infra fill:#7AA116,stroke:#232F3E,color:#fff
    
    class CSV_BUCKET,PARQUET_BUCKET,RESULTS_BUCKET storage
    class GLUE_DB,CSV_TABLE,PARQUET_TABLE catalog
    class ATHENA,OPTIMIZER query
    class GENERATOR,CONVERTER,BENCHMARK,LAMBDA processing
    class IAM,CLOUDWATCH,ENCRYPTION security
    class TERRAFORM infra
```

## Key Components

### Storage Layer (Orange - S3)
- **CSV Data Bucket**: Raw CSV files, date-partitioned, ~1 GB
- **Parquet Data Bucket**: Optimized Parquet files, Snappy compressed, ~300 MB (70% reduction)
- **Athena Results Bucket**: Query results with 30-day lifecycle policy

### Metadata & Catalog Layer (Purple - Glue)
- **AWS Glue Data Catalog**: Central metadata repository
- **csv_flights Table**: Schema for CSV data
- **parquet_flights Table**: Schema for Parquet data

### Query & Analytics Layer (Purple - Athena)
- **Amazon Athena Workgroup**: Serverless SQL query engine
- **Query Optimizer**: Column pruning, predicate pushdown, partition pruning

### Processing Layer (Blue - Python & Lambda)
- **generate_sample_data.py**: Creates realistic flight data
- **csv_to_parquet.py**: Converts CSV to Parquet format
- **performance_comparison.py**: Benchmarks query performance
- **Lambda Function**: Optional automation for conversion

### Security & Monitoring (Red - IAM & CloudWatch)
- **IAM Role**: Permissions for S3, Glue, and Athena access
- **CloudWatch**: Metrics, logs, and performance tracking
- **Encryption**: SSE-S3 encryption for all S3 buckets

### Infrastructure as Code (Green - Terraform)
- **Terraform Configuration**: Provisions all AWS resources

## Performance Benefits

| Metric | CSV (Baseline) | Parquet (Optimized) | Improvement |
|--------|----------------|---------------------|-------------|
| Storage Size | 1.0 GB | 0.3 GB | **70% reduction** |
| Data Scanned | 100% | 10-30% | **70-90% reduction** |
| Query Speed | 1x | 2-10x | **2-10x faster** |
| Query Cost | $5/TB | $0.50/TB | **90% savings** |

## Optimization Techniques

### Column Pruning
Parquet's columnar format allows Athena to read only the columns needed for a query.

### Predicate Pushdown
Parquet metadata enables Athena to skip entire row groups that don't match filter conditions.

### Partition Pruning
Date-based partitions enable scanning only relevant data subsets based on query filters.

### Dictionary Encoding
Stores unique values once with references, particularly effective for low-cardinality columns (carrier, origin, destination).

### Snappy Compression
Reduces storage costs and improves read performance with minimal CPU overhead.
