# UML Diagrams - Athena Query Performance Optimization

This directory contains comprehensive UML diagrams that illustrate the architecture, data flow, deployment, and code structure of the Athena Query Performance Optimization project using Parquet columnar storage on S3.

> 📖 **Quick Reference**: See [DIAGRAMS_OVERVIEW.md](DIAGRAMS_OVERVIEW.md) for a comprehensive overview of all diagrams, their purposes, and best practices for using them.

## 📊 Available Diagrams

### 1. Component Diagram (`component-diagram.puml`)

**Purpose**: Shows all system components and their relationships.

**Key Elements**:
- **Storage Layer**: S3 buckets for CSV, Parquet, and query results
- **Metadata & Catalog Layer**: AWS Glue Data Catalog with databases and tables
- **Query & Analytics Layer**: Amazon Athena workgroup and query engine
- **Processing Layer**: Python scripts and optional Lambda functions
- **Security & Monitoring**: IAM roles, encryption, CloudWatch metrics
- **Infrastructure as Code**: Terraform configuration files

**What it shows**:
- How components interact with each other
- Data flow between services
- Security and encryption relationships
- Infrastructure provisioning by Terraform

### 2. Sequence Diagram (`sequence-diagram.puml`)

**Purpose**: Illustrates the complete data flow from data generation to query execution.

**Key Phases**:
1. **Data Generation & Upload**: Creating sample CSV data and uploading to S3
2. **CSV to Parquet Conversion**: Reading CSV, optimizing, and converting to Parquet
3. **Query Execution - CSV Table**: Running queries on CSV format
4. **Query Execution - Parquet Table**: Running same queries on Parquet format
5. **Results Analysis & Reporting**: Comparing performance metrics

**What it shows**:
- Step-by-step data flow
- Interactions between components over time
- Optimization techniques applied during query execution
- Performance comparison between CSV and Parquet

### 3. Deployment Diagram (`deployment-diagram.puml`)

**Purpose**: Shows the physical deployment of components in AWS infrastructure.

**Key Layers**:
- **AWS Account & Region**: Overall AWS environment structure
- **Storage Layer**: S3 buckets with versioning and encryption
- **Data Catalog Layer**: Glue databases and tables
- **Query & Analytics Layer**: Athena workgroup configuration
- **Security Layer**: IAM roles and policies
- **Monitoring Layer**: CloudWatch metrics and CloudTrail logs
- **Automation Layer**: Optional Lambda functions and EventBridge schedules
- **Developer Workstation**: Local development environment

**What it shows**:
- Physical deployment topology
- Network boundaries and VPC endpoints
- Storage configurations and lifecycle policies
- Security boundaries and access patterns

### 4. Class Diagram (`class-diagram.puml`)

**Purpose**: Illustrates the object-oriented design of Python scripts.

**Key Packages**:
- **generate_sample_data**: `FlightDataGenerator` class for creating test data
- **csv_to_parquet**: `CSVToParquetConverter` class for format conversion
- **performance_comparison**: `AthenaPerformanceTester`, `QuerySet`, `PerformanceMetrics`, `ComparisonReport` classes

**What it shows**:
- Class structure and attributes
- Methods and their responsibilities
- Relationships between classes
- Integration with external libraries (boto3, pandas, pyarrow)
- Interaction with AWS services

## 🔧 How to Use These Diagrams

### Viewing PlantUML Diagrams

#### Option 1: Online PlantUML Editor
1. Go to [PlantUML Web Server](http://www.plantuml.com/plantuml/uml/)
2. Copy the content of any `.puml` file
3. Paste it into the editor
4. View the rendered diagram

#### Option 2: VS Code Extension
1. Install the [PlantUML extension](https://marketplace.visualstudio.com/items?itemName=jebbs.plantuml)
2. Open any `.puml` file in VS Code
3. Press `Alt+D` to preview the diagram

#### Option 3: Command Line (with PlantUML installed)
```bash
# Install PlantUML (requires Java)
brew install plantuml  # macOS
# or
sudo apt-get install plantuml  # Ubuntu/Debian

# Generate PNG from PUML
plantuml component-diagram.puml

# Generate SVG (better quality)
plantuml -tsvg component-diagram.puml
```

#### Option 4: Docker
```bash
# Generate diagrams using Docker
docker run -v $(pwd):/data plantuml/plantuml:latest -tsvg /data/*.puml
```

### Generating Images

To generate PNG/SVG images from all diagrams:

```bash
cd docs/uml

# Generate SVG (recommended for documentation)
plantuml -tsvg *.puml

# Generate PNG
plantuml -tpng *.puml

# Generate both
plantuml -tsvg -tpng *.puml
```

This will create:
- `component-diagram.svg` / `component-diagram.png`
- `sequence-diagram.svg` / `sequence-diagram.png`
- `deployment-diagram.svg` / `deployment-diagram.png`
- `class-diagram.svg` / `class-diagram.png`

## 📖 Diagram Descriptions

### Component Diagram Details

Shows the **logical architecture** with:
- **8 AWS Services**: S3 (3 buckets), Glue, Athena, IAM, CloudWatch, Lambda
- **3 Python Scripts**: Data generator, converter, performance tester
- **Terraform Modules**: Infrastructure as Code
- **Data Flow**: From raw CSV → conversion → optimized Parquet → querying
- **Optimization Notes**: Column pruning, predicate pushdown, compression ratios

**Use Cases**:
- Understanding overall system architecture
- Identifying component dependencies
- Planning infrastructure changes
- Explaining the solution to stakeholders

### Sequence Diagram Details

Shows the **temporal flow** across **5 phases**:
1. Data generation and S3 upload (engineer → generator → S3)
2. CSV to Parquet conversion (converter → S3 → Glue)
3. CSV table query execution (benchmark → Athena → CSV data)
4. Parquet table query execution (benchmark → Athena → Parquet data)
5. Performance comparison and reporting

**Highlights**:
- **CSV Query**: Full row scan, all columns read, 12s execution time
- **Parquet Query**: Column pruning, predicate pushdown, 2s execution time
- **Cost Comparison**: $0.005 (CSV) vs $0.0005 (Parquet) for same query

**Use Cases**:
- Understanding the complete data pipeline
- Debugging issues in the workflow
- Optimizing specific steps
- Training new team members

### Deployment Diagram Details

Shows the **physical infrastructure** with:
- **AWS Account** and **Region** boundaries
- **VPC** with optional VPC endpoints for private connectivity
- **S3 Buckets** with detailed configuration (versioning, encryption, lifecycle)
- **Glue Catalog** with database and table schemas
- **Athena Workgroup** with result configuration
- **IAM Roles** for data processor and query users
- **CloudWatch & CloudTrail** for monitoring and auditing
- **Lambda Functions** for optional automation
- **Developer Workstation** with Terraform and Python scripts

**Use Cases**:
- Planning AWS resource deployment
- Security and compliance reviews
- Cost optimization analysis
- Disaster recovery planning

### Class Diagram Details

Shows the **Python code structure** with:
- **FlightDataGenerator**: Creates realistic flight data with 11 fields
- **CSVToParquetConverter**: Handles S3 operations, data conversion, and Glue updates
- **AthenaPerformanceTester**: Executes queries and collects metrics
- **QuerySet**: Provides benchmark queries (4 query types)
- **PerformanceMetrics**: Tracks execution time, data scanned, cost
- **ComparisonReport**: Calculates improvements and savings

**Highlights**:
- Integration with boto3 for AWS services
- Use of pandas and pyarrow for data processing
- Separation of concerns (generation, conversion, testing)
- Reusable components with clear interfaces

**Use Cases**:
- Understanding code structure
- Planning code modifications
- Onboarding new developers
- API documentation

## 🎯 Key Insights from Diagrams

### Architecture Insights
- **Separation of Concerns**: Clear separation between storage, catalog, and query layers
- **Scalability**: Horizontally scalable with partitioning strategy
- **Cost Optimization**: Multiple optimization techniques (columnar storage, compression, partitioning)
- **Security**: Encryption at rest and in transit, IAM-based access control

### Performance Insights
- **70-90% Cost Reduction**: Achieved through column pruning and compression
- **2-10x Speed Improvement**: Columnar format enables faster query execution
- **Storage Efficiency**: 60-80% reduction in storage size with Parquet

### Implementation Insights
- **Simple Workflow**: 3 Python scripts handle the entire pipeline
- **Terraform Automation**: Infrastructure provisioned with code
- **Optional Automation**: Can be extended with Lambda for event-driven processing
- **Monitoring Ready**: CloudWatch integration for observability

## 📚 Related Documentation

- [ARCHITECTURE.md](../ARCHITECTURE.md) - Detailed architecture documentation
- [DEA_C01_BEST_PRACTICES.md](../DEA_C01_BEST_PRACTICES.md) - AWS DEA-C01 best practices
- [DEPLOYMENT_GUIDE.md](../DEPLOYMENT_GUIDE.md) - Step-by-step deployment instructions
- [README.md](../../README.md) - Main project documentation

## 🔄 Keeping Diagrams Updated

When making changes to the system:
1. Update the relevant `.puml` file(s)
2. Regenerate the images using PlantUML
3. Commit both the `.puml` source and generated images
4. Update this README if new diagrams are added

## 💡 Tips for Creating New Diagrams

1. **Use PlantUML syntax** for consistency with existing diagrams
2. **Include AWS icons** using the AWS PlantUML library for visual clarity
3. **Add notes** to explain complex concepts or configurations
4. **Keep it focused** - create separate diagrams for different concerns
5. **Test rendering** before committing to ensure proper display

## 📝 Diagram Maintenance

| Diagram | Last Updated | Frequency | Trigger |
|---------|-------------|-----------|---------|
| Component Diagram | Initial | On architecture changes | New AWS services added |
| Sequence Diagram | Initial | On workflow changes | New steps in pipeline |
| Deployment Diagram | Initial | On infrastructure changes | Terraform changes |
| Class Diagram | Initial | On code structure changes | New classes/modules |

## 🤝 Contributing

When contributing changes that affect the architecture:
1. Update the relevant UML diagram(s)
2. Regenerate the images
3. Update this README if needed
4. Include diagram updates in your pull request

---

**Note**: These diagrams use PlantUML with AWS icon library for professional-looking architecture diagrams. The AWS icons are loaded from the official AWS PlantUML repository.
