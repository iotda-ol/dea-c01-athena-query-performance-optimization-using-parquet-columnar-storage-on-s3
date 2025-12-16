output "csv_bucket_name" {
  description = "Name of the S3 bucket for CSV data"
  value       = aws_s3_bucket.csv_data.id
}

output "parquet_bucket_name" {
  description = "Name of the S3 bucket for Parquet data"
  value       = aws_s3_bucket.parquet_data.id
}

output "athena_results_bucket_name" {
  description = "Name of the S3 bucket for Athena results"
  value       = aws_s3_bucket.athena_results.id
}

output "glue_database_name" {
  description = "Name of the Glue database"
  value       = aws_glue_catalog_database.flight_data.name
}

output "csv_table_name" {
  description = "Name of the Glue table for CSV data"
  value       = aws_glue_catalog_table.csv_flights.name
}

output "parquet_table_name" {
  description = "Name of the Glue table for Parquet data"
  value       = aws_glue_catalog_table.parquet_flights.name
}

output "athena_workgroup_name" {
  description = "Name of the Athena workgroup"
  value       = aws_athena_workgroup.optimization_demo.name
}

output "data_processor_role_arn" {
  description = "ARN of the IAM role for data processing"
  value       = aws_iam_role.data_processor.arn
}
