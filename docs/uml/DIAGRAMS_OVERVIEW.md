# UML Diagrams Overview

This document provides a comprehensive overview of all UML diagrams created for the Athena Query Performance Optimization project.

## 📊 Diagram Types

We have created **4 comprehensive UML diagrams** covering different architectural views:

### 1. Component Diagram 🔧
**File:** `component-diagram.puml` | **Format:** PlantUML

**Purpose:** Shows the logical structure of the system, including all AWS services, Python scripts, and infrastructure components.

**Key Features:**
- 8 AWS Services integrated (S3, Glue, Athena, IAM, CloudWatch, Lambda, etc.)
- 3 Python processing scripts
- Terraform infrastructure configuration
- Data flow relationships
- Security and encryption layers
- Optimization techniques documented

**Use this when:**
- Understanding overall system architecture
- Planning component additions or changes
- Explaining the solution to stakeholders
- Onboarding new team members

---

### 2. Sequence Diagram ⏱️
**File:** `sequence-diagram.puml` | **Format:** PlantUML

**Purpose:** Illustrates the temporal flow of data through the system from generation to query execution.

**Key Phases:**
1. **Data Generation & Upload** - Creating and uploading CSV files
2. **CSV to Parquet Conversion** - Converting and optimizing data format
3. **CSV Query Execution** - Baseline query performance
4. **Parquet Query Execution** - Optimized query performance
5. **Results Analysis** - Performance comparison and reporting

**Performance Metrics Shown:**
- CSV Query: 12s execution, 1 GB scanned, $0.005 cost
- Parquet Query: 2s execution, 0.1 GB scanned, $0.0005 cost
- **6x faster, 90% cost reduction**

**Use this when:**
- Debugging data flow issues
- Understanding timing and order of operations
- Optimizing specific workflow steps
- Documenting API interactions

---

### 3. Deployment Diagram 🏗️
**File:** `deployment-diagram.puml` | **Format:** PlantUML

**Purpose:** Shows the physical deployment topology in AWS, including all resources, configurations, and network boundaries.

**Infrastructure Layers:**
- **Storage Layer**: S3 buckets with versioning, encryption, lifecycle policies
- **Data Catalog Layer**: Glue databases, tables, and partitions
- **Query & Analytics Layer**: Athena workgroup configuration
- **Security Layer**: IAM roles, policies, and encryption
- **Monitoring Layer**: CloudWatch metrics and CloudTrail logs
- **Automation Layer**: Lambda functions and EventBridge schedules
- **Developer Workstation**: Local development tools

**Detailed Configuration:**
- Bucket policies and encryption settings
- IAM role permissions and trust relationships
- VPC endpoints for private connectivity
- Lifecycle policies for cost optimization

**Use this when:**
- Planning infrastructure deployment
- Security and compliance reviews
- Cost optimization analysis
- Disaster recovery planning

---

### 4. Class Diagram 📚
**File:** `class-diagram.puml` | **Format:** PlantUML

**Purpose:** Documents the object-oriented design of Python scripts, showing classes, methods, and relationships.

**Python Modules:**

#### `generate_sample_data.py`
- **FlightDataGenerator** class
  - Generates realistic flight data
  - Creates CSV files with date partitioning
  - Supports configurable date ranges

#### `csv_to_parquet.py`
- **CSVToParquetConverter** class
  - S3 file operations
  - Data type optimization
  - Parquet conversion with compression
  - Glue catalog partition management

#### `performance_comparison.py`
- **AthenaPerformanceTester** class
- **QuerySet** class (4 benchmark queries)
- **PerformanceMetrics** class
- **ComparisonReport** class

**External Dependencies:**
- boto3 (AWS SDK)
- pandas (Data processing)
- pyarrow (Parquet format)

**Use this when:**
- Understanding code structure
- Planning code modifications
- Reviewing Python script architecture
- Creating API documentation

---

## 🎨 Rendering Options

### Option 1: GitHub Mermaid Diagram (No Tools Required)
View the **simplified component diagram** in Mermaid format:
- **File:** `component-diagram-mermaid.md`
- **Renders directly on GitHub** - no tools needed
- Simplified but covers all major components
- Color-coded by AWS service type

### Option 2: Online PlantUML Viewer
1. Go to [PlantUML Web Server](http://www.plantuml.com/plantuml/uml/)
2. Copy content from any `.puml` file
3. Paste and view instantly
4. Export as PNG/SVG

### Option 3: VS Code Extension
1. Install [PlantUML extension](https://marketplace.visualstudio.com/items?itemName=jebbs.plantuml)
2. Open `.puml` file
3. Press `Alt+D` for preview
4. Right-click to export

### Option 4: Command Line
```bash
# Using Docker (recommended)
docker run --rm -v $(pwd):/data plantuml/plantuml:latest -tsvg /data/*.puml

# Using local PlantUML (requires Java)
plantuml -tsvg *.puml
```

---

## 📈 Diagram Statistics

| Diagram | Components | Relationships | Complexity | Detail Level |
|---------|-----------|---------------|------------|--------------|
| Component | 30+ | 40+ | High | Comprehensive |
| Sequence | 10 participants | 50+ interactions | Very High | Step-by-step |
| Deployment | 25+ resources | 35+ connections | High | Infrastructure |
| Class | 15 classes | 20+ relationships | Medium | Code structure |

---

## 💡 Best Practices for Using These Diagrams

### For Architects
- Start with **Component Diagram** for overall system understanding
- Use **Deployment Diagram** for infrastructure planning
- Reference **Sequence Diagram** for workflow optimization

### For Developers
- Study **Class Diagram** before modifying Python scripts
- Follow **Sequence Diagram** for understanding data flow
- Check **Component Diagram** for service integration points

### For DevOps Engineers
- Focus on **Deployment Diagram** for infrastructure deployment
- Use **Component Diagram** for understanding AWS service relationships
- Reference **Sequence Diagram** for automation opportunities

### For Project Managers
- Share **Component Diagram** in stakeholder presentations
- Use **Sequence Diagram** metrics for performance discussions
- Reference **Deployment Diagram** for cost and resource planning

---

## 🔄 Maintenance Guidelines

### When to Update Diagrams

| Change Type | Affected Diagrams |
|-------------|------------------|
| New AWS service added | Component, Deployment |
| Python script modified | Class |
| Workflow step added | Sequence |
| Infrastructure change | Deployment, Component |
| New Python module | Class |
| Security policy change | Deployment, Component |

### Update Process
1. Modify the relevant `.puml` file(s)
2. Test rendering with PlantUML
3. Update this overview if needed
4. Commit both source and generated images
5. Update references in documentation

---

## 🎯 Key Architectural Insights from Diagrams

### Storage Optimization
- **70% storage reduction** with Parquet + Snappy compression
- Columnar format enables efficient compression
- Date-based partitioning for query optimization

### Query Performance
- **2-10x faster queries** with Parquet format
- Column pruning reduces I/O significantly
- Predicate pushdown skips irrelevant data
- Partition pruning scans only needed dates

### Cost Optimization
- **70-90% cost reduction** on Athena queries
- Pay only for data scanned ($5/TB)
- Parquet scans 10-30% vs CSV's 100%
- S3 storage costs reduced by 70%

### Scalability
- Horizontally scalable with partitioning
- Serverless components (Athena, Lambda)
- No infrastructure management
- Handles petabyte-scale datasets

### Security
- Encryption at rest (SSE-S3)
- IAM-based access control
- VPC endpoints for private connectivity
- CloudTrail audit logging

---

## 📚 Related Documentation

- [Main README](../../README.md) - Project overview and quick start
- [Architecture Details](../ARCHITECTURE.md) - Detailed architecture documentation
- [Deployment Guide](../DEPLOYMENT_GUIDE.md) - Step-by-step deployment
- [DEA-C01 Best Practices](../DEA_C01_BEST_PRACTICES.md) - AWS certification alignment

---

## 🤝 Contributing

When updating diagrams:
1. Maintain consistency with existing style
2. Use AWS PlantUML icons for AWS services
3. Include notes for complex concepts
4. Test rendering before committing
5. Update this overview document

---

## 📝 Feedback and Improvements

These diagrams are designed to provide comprehensive documentation of the system architecture. If you find areas for improvement:

1. Open an issue describing the enhancement
2. Submit a PR with updated diagrams
3. Ensure diagrams render correctly
4. Update relevant documentation

---

**Created:** 2024
**Format:** PlantUML & Mermaid
**Tool Requirements:** PlantUML (Java-based) or Online Viewer
**AWS Icon Library:** AWS PlantUML v14.0
