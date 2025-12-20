#!/usr/bin/env python3
"""
CSV to Parquet Conversion Script
Converts daily CSV flight data to Parquet format with date-based partitioning
"""

import os
import sys
import boto3
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
from datetime import datetime
from io import BytesIO
import argparse


class CSVToParquetConverter:
    """Converts CSV files to Parquet format with S3 integration"""
    
    def __init__(self, csv_bucket, parquet_bucket, glue_database, region='us-east-1'):
        self.csv_bucket = csv_bucket
        self.parquet_bucket = parquet_bucket
        self.glue_database = glue_database
        self.region = region
        
        self.s3_client = boto3.client('s3', region_name=region)
        self.glue_client = boto3.client('glue', region_name=region)
    
    def list_csv_files(self, prefix='flights/'):
        """List all CSV files in the source bucket"""
        try:
            response = self.s3_client.list_objects_v2(
                Bucket=self.csv_bucket,
                Prefix=prefix
            )
            
            if 'Contents' not in response:
                print(f"No files found in s3://{self.csv_bucket}/{prefix}")
                return []
            
            csv_files = [
                obj['Key'] for obj in response['Contents']
                if obj['Key'].endswith('.csv')
            ]
            return csv_files
        except Exception as e:
            print(f"Error listing CSV files: {e}")
            return []
    
    def read_csv_from_s3(self, key):
        """Read CSV file from S3 into pandas DataFrame"""
        try:
            response = self.s3_client.get_object(Bucket=self.csv_bucket, Key=key)
            df = pd.read_csv(BytesIO(response['Body'].read()))
            return df
        except Exception as e:
            print(f"Error reading CSV from S3: {e}")
            return None
    
    def convert_csv_to_parquet(self, csv_key):
        """Convert a single CSV file to Parquet format"""
        print(f"Processing: {csv_key}")
        
        # Read CSV
        df = self.read_csv_from_s3(csv_key)
        if df is None or df.empty:
            print(f"Skipping empty or invalid file: {csv_key}")
            return False
        
        # Extract date from path (expected format: flights/date=YYYY-MM-DD/file.csv)
        try:
            if 'date=' in csv_key:
                date_str = csv_key.split('date=')[1].split('/')[0]
            else:
                # If no date partition in path, use current date
                date_str = datetime.now().strftime('%Y-%m-%d')
                print(f"No date partition found, using: {date_str}")
        except Exception as e:
            print(f"Error extracting date from path: {e}")
            date_str = datetime.now().strftime('%Y-%m-%d')
        
        # Optimize data types
        df = self.optimize_datatypes(df)
        
        # Convert to PyArrow Table for better control
        table = pa.Table.from_pandas(df)
        
        # Write to Parquet with compression
        parquet_buffer = BytesIO()
        pq.write_table(
            table,
            parquet_buffer,
            compression='snappy',
            use_dictionary=True,
            version='2.6'
        )
        
        # Upload to S3
        parquet_key = f"flights/date={date_str}/data.parquet"
        try:
            self.s3_client.put_object(
                Bucket=self.parquet_bucket,
                Key=parquet_key,
                Body=parquet_buffer.getvalue()
            )
            print(f"Successfully converted: {csv_key} -> {parquet_key}")
            
            # Add partition to Glue Catalog
            self.add_glue_partition(date_str, parquet_key)
            return True
        except Exception as e:
            print(f"Error uploading Parquet file: {e}")
            return False
    
    def optimize_datatypes(self, df):
        """Optimize DataFrame datatypes for Parquet storage"""
        # Convert boolean columns
        if 'cancelled' in df.columns:
            df['cancelled'] = df['cancelled'].astype(bool)
        
        # Convert integer columns with validation
        int_columns = ['duration_minutes', 'distance_miles', 'delay_minutes']
        for col in int_columns:
            if col in df.columns:
                # Convert to numeric, track conversion issues
                numeric_series = pd.to_numeric(df[col], errors='coerce')
                null_count = numeric_series.isna().sum()
                original_null_count = df[col].isna().sum()
                
                # Log if new nulls were introduced by conversion
                if null_count > original_null_count:
                    invalid_count = null_count - original_null_count
                    print(f"Warning: {invalid_count} invalid values in '{col}' converted to NaN")
                
                df[col] = numeric_series.astype('Int32')
        
        # Convert float columns with validation
        if 'price' in df.columns:
            numeric_price = pd.to_numeric(df['price'], errors='coerce')
            null_count = numeric_price.isna().sum()
            original_null_count = df['price'].isna().sum()
            
            if null_count > original_null_count:
                invalid_count = null_count - original_null_count
                print(f"Warning: {invalid_count} invalid values in 'price' converted to NaN")
            
            df['price'] = numeric_price.astype('float64')
        
        # Convert string columns to categorical for better compression
        string_columns = ['flight_id', 'carrier', 'origin', 'destination']
        for col in string_columns:
            if col in df.columns:
                df[col] = df[col].astype('string')
        
        return df
    
    def add_glue_partition(self, date_str, parquet_key):
        """Add partition to Glue Catalog for the Parquet table"""
        try:
            partition_location = f"s3://{self.parquet_bucket}/flights/date={date_str}/"
            
            self.glue_client.create_partition(
                DatabaseName=self.glue_database,
                TableName='parquet_flights',
                PartitionInput={
                    'Values': [date_str],
                    'StorageDescriptor': {
                        'Location': partition_location,
                        'InputFormat': 'org.apache.hadoop.hive.ql.io.parquet.MapredParquetInputFormat',
                        'OutputFormat': 'org.apache.hadoop.hive.ql.io.parquet.MapredParquetOutputFormat',
                        'SerdeInfo': {
                            'SerializationLibrary': 'org.apache.hadoop.hive.ql.io.parquet.serde.ParquetHiveSerDe',
                            'Parameters': {'serialization.format': '1'}
                        },
                        'Columns': [
                            {'Name': 'flight_id', 'Type': 'string'},
                            {'Name': 'carrier', 'Type': 'string'},
                            {'Name': 'origin', 'Type': 'string'},
                            {'Name': 'destination', 'Type': 'string'},
                            {'Name': 'departure_time', 'Type': 'string'},
                            {'Name': 'arrival_time', 'Type': 'string'},
                            {'Name': 'duration_minutes', 'Type': 'int'},
                            {'Name': 'distance_miles', 'Type': 'int'},
                            {'Name': 'delay_minutes', 'Type': 'int'},
                            {'Name': 'cancelled', 'Type': 'boolean'},
                            {'Name': 'price', 'Type': 'double'}
                        ]
                    }
                }
            )
            print(f"Added Glue partition for date={date_str}")
        except self.glue_client.exceptions.AlreadyExistsException:
            print(f"Partition already exists for date={date_str}")
        except Exception as e:
            print(f"Error adding Glue partition: {e}")
    
    def process_all_csv_files(self):
        """Process all CSV files in the bucket"""
        csv_files = self.list_csv_files()
        
        if not csv_files:
            print("No CSV files to process")
            return
        
        print(f"Found {len(csv_files)} CSV files to convert")
        
        success_count = 0
        for csv_file in csv_files:
            if self.convert_csv_to_parquet(csv_file):
                success_count += 1
        
        print(f"\nConversion complete: {success_count}/{len(csv_files)} files successful")


def main():
    parser = argparse.ArgumentParser(
        description='Convert CSV flight data to Parquet format'
    )
    parser.add_argument(
        '--csv-bucket',
        required=True,
        help='S3 bucket containing CSV files'
    )
    parser.add_argument(
        '--parquet-bucket',
        required=True,
        help='S3 bucket for Parquet files'
    )
    parser.add_argument(
        '--glue-database',
        required=True,
        help='AWS Glue database name'
    )
    parser.add_argument(
        '--region',
        default='us-east-1',
        help='AWS region (default: us-east-1)'
    )
    
    args = parser.parse_args()
    
    converter = CSVToParquetConverter(
        csv_bucket=args.csv_bucket,
        parquet_bucket=args.parquet_bucket,
        glue_database=args.glue_database,
        region=args.region
    )
    
    converter.process_all_csv_files()


if __name__ == '__main__':
    main()
