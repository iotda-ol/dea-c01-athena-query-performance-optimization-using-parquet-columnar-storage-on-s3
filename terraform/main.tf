terraform {
  required_version = ">= 1.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = var.aws_region
}

# S3 Bucket for CSV data (source)
resource "aws_s3_bucket" "csv_data" {
  bucket = "${var.project_name}-csv-data-${var.environment}"

  tags = {
    Name        = "CSV Flight Data"
    Environment = var.environment
    Project     = var.project_name
  }
}

resource "aws_s3_bucket_versioning" "csv_data" {
  bucket = aws_s3_bucket.csv_data.id

  versioning_configuration {
    status = "Enabled"
  }
}

# S3 Bucket for Parquet data (optimized)
resource "aws_s3_bucket" "parquet_data" {
  bucket = "${var.project_name}-parquet-data-${var.environment}"

  tags = {
    Name        = "Parquet Flight Data"
    Environment = var.environment
    Project     = var.project_name
  }
}

resource "aws_s3_bucket_versioning" "parquet_data" {
  bucket = aws_s3_bucket.parquet_data.id

  versioning_configuration {
    status = "Enabled"
  }
}

# S3 Bucket for Athena query results
resource "aws_s3_bucket" "athena_results" {
  bucket = "${var.project_name}-athena-results-${var.environment}"

  tags = {
    Name        = "Athena Query Results"
    Environment = var.environment
    Project     = var.project_name
  }
}

resource "aws_s3_bucket_lifecycle_configuration" "athena_results" {
  bucket = aws_s3_bucket.athena_results.id

  rule {
    id     = "delete-old-results"
    status = "Enabled"

    expiration {
      days = 30
    }
  }
}

# AWS Glue Database
resource "aws_glue_catalog_database" "flight_data" {
  name        = "${var.project_name}_${var.environment}"
  description = "Database for flight metrics data"
}

# AWS Glue Table for CSV data
resource "aws_glue_catalog_table" "csv_flights" {
  name          = "csv_flights"
  database_name = aws_glue_catalog_database.flight_data.name
  table_type    = "EXTERNAL_TABLE"

  parameters = {
    EXTERNAL              = "TRUE"
    "skip.header.line.count" = "1"
  }

  storage_descriptor {
    location      = "s3://${aws_s3_bucket.csv_data.bucket}/flights/"
    input_format  = "org.apache.hadoop.mapred.TextInputFormat"
    output_format = "org.apache.hadoop.hive.ql.io.HiveIgnoreKeyTextOutputFormat"

    ser_de_info {
      name                  = "csv-serde"
      serialization_library = "org.apache.hadoop.hive.serde2.lazy.LazySimpleSerDe"
      parameters = {
        "field.delim" = ","
        "skip.header.line.count" = "1"
      }
    }

    columns {
      name = "flight_id"
      type = "string"
    }

    columns {
      name = "carrier"
      type = "string"
    }

    columns {
      name = "origin"
      type = "string"
    }

    columns {
      name = "destination"
      type = "string"
    }

    columns {
      name = "departure_time"
      type = "string"
    }

    columns {
      name = "arrival_time"
      type = "string"
    }

    columns {
      name = "duration_minutes"
      type = "int"
    }

    columns {
      name = "distance_miles"
      type = "int"
    }

    columns {
      name = "delay_minutes"
      type = "int"
    }

    columns {
      name = "cancelled"
      type = "boolean"
    }

    columns {
      name = "price"
      type = "double"
    }
  }

  partition_keys {
    name = "date"
    type = "string"
  }
}

# AWS Glue Table for Parquet data
resource "aws_glue_catalog_table" "parquet_flights" {
  name          = "parquet_flights"
  database_name = aws_glue_catalog_database.flight_data.name
  table_type    = "EXTERNAL_TABLE"

  parameters = {
    EXTERNAL = "TRUE"
    "parquet.compression" = "SNAPPY"
  }

  storage_descriptor {
    location      = "s3://${aws_s3_bucket.parquet_data.bucket}/flights/"
    input_format  = "org.apache.hadoop.hive.ql.io.parquet.MapredParquetInputFormat"
    output_format = "org.apache.hadoop.hive.ql.io.parquet.MapredParquetOutputFormat"

    ser_de_info {
      name                  = "parquet-serde"
      serialization_library = "org.apache.hadoop.hive.ql.io.parquet.serde.ParquetHiveSerDe"
      parameters = {
        "serialization.format" = "1"
      }
    }

    columns {
      name = "flight_id"
      type = "string"
    }

    columns {
      name = "carrier"
      type = "string"
    }

    columns {
      name = "origin"
      type = "string"
    }

    columns {
      name = "destination"
      type = "string"
    }

    columns {
      name = "departure_time"
      type = "string"
    }

    columns {
      name = "arrival_time"
      type = "string"
    }

    columns {
      name = "duration_minutes"
      type = "int"
    }

    columns {
      name = "distance_miles"
      type = "int"
    }

    columns {
      name = "delay_minutes"
      type = "int"
    }

    columns {
      name = "cancelled"
      type = "boolean"
    }

    columns {
      name = "price"
      type = "double"
    }
  }

  partition_keys {
    name = "date"
    type = "string"
  }
}

# Athena Workgroup
resource "aws_athena_workgroup" "optimization_demo" {
  name = "${var.project_name}-${var.environment}"

  configuration {
    enforce_workgroup_configuration    = true
    publish_cloudwatch_metrics_enabled = true

    result_configuration {
      output_location = "s3://${aws_s3_bucket.athena_results.bucket}/output/"

      encryption_configuration {
        encryption_option = "SSE_S3"
      }
    }
  }

  tags = {
    Name        = "Athena Workgroup"
    Environment = var.environment
    Project     = var.project_name
  }
}

# IAM Role for Lambda/Glue (if needed for automation)
resource "aws_iam_role" "data_processor" {
  name = "${var.project_name}-data-processor-${var.environment}"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = [
            "lambda.amazonaws.com",
            "glue.amazonaws.com"
          ]
        }
      }
    ]
  })

  tags = {
    Name        = "Data Processor Role"
    Environment = var.environment
    Project     = var.project_name
  }
}

# IAM Policy for data processing
resource "aws_iam_role_policy" "data_processor_policy" {
  name = "${var.project_name}-data-processor-policy"
  role = aws_iam_role.data_processor.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "s3:GetObject",
          "s3:PutObject",
          "s3:ListBucket",
          "s3:DeleteObject"
        ]
        Resource = [
          "${aws_s3_bucket.csv_data.arn}/*",
          "${aws_s3_bucket.csv_data.arn}",
          "${aws_s3_bucket.parquet_data.arn}/*",
          "${aws_s3_bucket.parquet_data.arn}"
        ]
      },
      {
        Effect = "Allow"
        Action = [
          "glue:GetDatabase",
          "glue:GetTable",
          "glue:GetPartitions",
          "glue:BatchCreatePartition",
          "glue:CreatePartition",
          "glue:UpdatePartition"
        ]
        Resource = [
          "arn:aws:glue:${var.aws_region}:*:catalog",
          "arn:aws:glue:${var.aws_region}:*:database/${aws_glue_catalog_database.flight_data.name}",
          "arn:aws:glue:${var.aws_region}:*:table/${aws_glue_catalog_database.flight_data.name}/*"
        ]
      },
      {
        Effect = "Allow"
        Action = [
          "logs:CreateLogGroup",
          "logs:CreateLogStream",
          "logs:PutLogEvents"
        ]
        Resource = "arn:aws:logs:${var.aws_region}:*:*"
      },
      {
        Effect = "Allow"
        Action = [
          "athena:StartQueryExecution",
          "athena:GetQueryExecution",
          "athena:GetQueryResults"
        ]
        Resource = "*"
      }
    ]
  })
}
