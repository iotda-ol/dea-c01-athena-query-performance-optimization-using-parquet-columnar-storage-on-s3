#!/usr/bin/env python3
"""
Athena Performance Comparison Script
Compares query performance and cost between CSV and Parquet formats
"""

import boto3
import time
import argparse
from datetime import datetime
import json


class AthenaPerformanceTester:
    """Test and compare Athena query performance"""
    
    def __init__(self, workgroup, database, output_location, region='us-east-1'):
        self.workgroup = workgroup
        self.database = database
        self.output_location = output_location
        self.region = region
        
        self.athena_client = boto3.client('athena', region_name=region)
        self.s3_client = boto3.client('s3', region_name=region)
    
    def execute_query(self, query, table_name):
        """Execute an Athena query and return execution details"""
        print(f"\nExecuting query on {table_name}...")
        print(f"Query: {query}")
        
        try:
            # Start query execution
            response = self.athena_client.start_query_execution(
                QueryString=query,
                QueryExecutionContext={'Database': self.database},
                ResultConfiguration={'OutputLocation': self.output_location},
                WorkGroup=self.workgroup
            )
            
            query_execution_id = response['QueryExecutionId']
            
            # Wait for query to complete
            start_time = time.time()
            while True:
                query_status = self.athena_client.get_query_execution(
                    QueryExecutionId=query_execution_id
                )
                
                status = query_status['QueryExecution']['Status']['State']
                
                if status in ['SUCCEEDED', 'FAILED', 'CANCELLED']:
                    break
                
                time.sleep(1)
            
            end_time = time.time()
            execution_time = end_time - start_time
            
            # Get query statistics
            stats = query_status['QueryExecution']['Statistics']
            
            result = {
                'table': table_name,
                'query_execution_id': query_execution_id,
                'status': status,
                'execution_time_seconds': round(execution_time, 2),
                'data_scanned_mb': round(
                    stats.get('DataScannedInBytes', 0) / (1024 * 1024), 2
                ),
                'engine_execution_time_ms': stats.get('EngineExecutionTimeInMillis', 0),
                'query_queue_time_ms': stats.get('QueryQueueTimeInMillis', 0),
                'query_planning_time_ms': stats.get('QueryPlanningTimeInMillis', 0),
                'service_processing_time_ms': stats.get('ServiceProcessingTimeInMillis', 0),
            }
            
            # Calculate cost (Athena charges $5 per TB scanned, using decimal TB)
            cost_per_tb = 5.0
            data_scanned_tb = stats.get('DataScannedInBytes', 0) / (1000 ** 4)
            result['estimated_cost_usd'] = round(data_scanned_tb * cost_per_tb, 6)
            
            return result
            
        except Exception as e:
            print(f"Error executing query: {e}")
            return None
    
    def run_test_queries(self, csv_table, parquet_table):
        """Run a suite of test queries on both formats"""
        
        test_queries = [
            {
                'name': 'Full Table Scan',
                'description': 'Count all records',
                'query': "SELECT COUNT(*) as total_flights FROM {table}"
            },
            {
                'name': 'Column Pruning Test',
                'description': 'Select specific columns only',
                'query': "SELECT carrier, COUNT(*) as flight_count FROM {table} GROUP BY carrier ORDER BY flight_count DESC"
            },
            {
                'name': 'Predicate Pushdown Test',
                'description': 'Filter by partition and column',
                'query': "SELECT carrier, origin, destination, delay_minutes FROM {table} WHERE date = '2024-01-01' AND delay_minutes > 60"
            },
            {
                'name': 'Aggregation Test',
                'description': 'Complex aggregation with multiple columns',
                'query': "SELECT origin, AVG(delay_minutes) as avg_delay, AVG(price) as avg_price, COUNT(*) as flight_count FROM {table} WHERE date BETWEEN '2024-01-01' AND '2024-01-07' GROUP BY origin ORDER BY avg_delay DESC LIMIT 10"
            },
            {
                'name': 'Selective Column Read',
                'description': 'Read only 2 columns from entire dataset',
                'query': "SELECT carrier, price FROM {table} WHERE price > 500"
            }
        ]
        
        results = []
        
        for test in test_queries:
            print(f"\n{'='*60}")
            print(f"Test: {test['name']}")
            print(f"Description: {test['description']}")
            print(f"{'='*60}")
            
            # Test CSV
            csv_query = test['query'].format(table=csv_table)
            csv_result = self.execute_query(csv_query, f"{csv_table} (CSV)")
            
            if csv_result:
                csv_result['test_name'] = test['name']
                csv_result['test_description'] = test['description']
                csv_result['format'] = 'CSV'
            
            # Test Parquet
            parquet_query = test['query'].format(table=parquet_table)
            parquet_result = self.execute_query(parquet_query, f"{parquet_table} (Parquet)")
            
            if parquet_result:
                parquet_result['test_name'] = test['name']
                parquet_result['test_description'] = test['description']
                parquet_result['format'] = 'Parquet'
            
            # Compare results
            if csv_result and parquet_result:
                print(f"\n--- Comparison ---")
                print(f"CSV Data Scanned: {csv_result['data_scanned_mb']} MB")
                print(f"Parquet Data Scanned: {parquet_result['data_scanned_mb']} MB")
                
                scan_reduction = (
                    (csv_result['data_scanned_mb'] - parquet_result['data_scanned_mb']) 
                    / csv_result['data_scanned_mb'] * 100
                ) if csv_result['data_scanned_mb'] > 0 else 0
                print(f"Data Scan Reduction: {scan_reduction:.2f}%")
                
                print(f"\nCSV Execution Time: {csv_result['execution_time_seconds']}s")
                print(f"Parquet Execution Time: {parquet_result['execution_time_seconds']}s")
                
                time_improvement = (
                    (csv_result['execution_time_seconds'] - parquet_result['execution_time_seconds']) 
                    / csv_result['execution_time_seconds'] * 100
                ) if csv_result['execution_time_seconds'] > 0 else 0
                print(f"Time Improvement: {time_improvement:.2f}%")
                
                print(f"\nCSV Cost: ${csv_result['estimated_cost_usd']}")
                print(f"Parquet Cost: ${parquet_result['estimated_cost_usd']}")
                
                cost_savings = (
                    (csv_result['estimated_cost_usd'] - parquet_result['estimated_cost_usd']) 
                    / csv_result['estimated_cost_usd'] * 100
                ) if csv_result['estimated_cost_usd'] > 0 else 0
                print(f"Cost Savings: {cost_savings:.2f}%")
                
                comparison = {
                    'csv': csv_result,
                    'parquet': parquet_result,
                    'improvements': {
                        'data_scan_reduction_percent': round(scan_reduction, 2),
                        'time_improvement_percent': round(time_improvement, 2),
                        'cost_savings_percent': round(cost_savings, 2)
                    }
                }
                results.append(comparison)
        
        return results
    
    def generate_report(self, results, output_file='performance_report.json'):
        """Generate a JSON report of the performance comparison"""
        report = {
            'timestamp': datetime.now().isoformat(),
            'workgroup': self.workgroup,
            'database': self.database,
            'test_results': results
        }
        
        with open(output_file, 'w') as f:
            json.dump(report, f, indent=2)
        
        print(f"\n{'='*60}")
        print(f"Report saved to: {output_file}")
        print(f"{'='*60}")
        
        # Summary statistics
        print(f"\n{'='*60}")
        print("OVERALL SUMMARY")
        print(f"{'='*60}")
        
        avg_scan_reduction = sum(
            r['improvements']['data_scan_reduction_percent'] 
            for r in results
        ) / len(results) if results else 0
        
        avg_time_improvement = sum(
            r['improvements']['time_improvement_percent'] 
            for r in results
        ) / len(results) if results else 0
        
        avg_cost_savings = sum(
            r['improvements']['cost_savings_percent'] 
            for r in results
        ) / len(results) if results else 0
        
        print(f"Average Data Scan Reduction: {avg_scan_reduction:.2f}%")
        print(f"Average Time Improvement: {avg_time_improvement:.2f}%")
        print(f"Average Cost Savings: {avg_cost_savings:.2f}%")


def main():
    parser = argparse.ArgumentParser(
        description='Compare Athena query performance between CSV and Parquet'
    )
    parser.add_argument(
        '--workgroup',
        required=True,
        help='Athena workgroup name'
    )
    parser.add_argument(
        '--database',
        required=True,
        help='Glue database name'
    )
    parser.add_argument(
        '--csv-table',
        default='csv_flights',
        help='CSV table name'
    )
    parser.add_argument(
        '--parquet-table',
        default='parquet_flights',
        help='Parquet table name'
    )
    parser.add_argument(
        '--output-location',
        required=True,
        help='S3 location for query results (e.g., s3://bucket/path/)'
    )
    parser.add_argument(
        '--region',
        default='us-east-1',
        help='AWS region'
    )
    parser.add_argument(
        '--report-file',
        default='performance_report.json',
        help='Output file for performance report'
    )
    
    args = parser.parse_args()
    
    tester = AthenaPerformanceTester(
        workgroup=args.workgroup,
        database=args.database,
        output_location=args.output_location,
        region=args.region
    )
    
    results = tester.run_test_queries(args.csv_table, args.parquet_table)
    tester.generate_report(results, args.report_file)


if __name__ == '__main__':
    main()
