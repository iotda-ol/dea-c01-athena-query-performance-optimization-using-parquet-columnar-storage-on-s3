#!/usr/bin/env python3
"""
Generate Sample Flight Data
Creates sample CSV files with daily flight metrics for testing
"""

import os
import csv
import random
import argparse
from datetime import datetime, timedelta
from pathlib import Path


class FlightDataGenerator:
    """Generates realistic sample flight data"""
    
    CARRIERS = ['AA', 'DL', 'UA', 'WN', 'B6', 'AS', 'NK', 'F9']
    
    AIRPORTS = [
        'ATL', 'DFW', 'DEN', 'ORD', 'LAX', 'CLT', 'MCO', 'LAS',
        'PHX', 'MIA', 'SEA', 'IAH', 'JFK', 'EWR', 'FLL', 'MSP',
        'SFO', 'DTW', 'BOS', 'PHL', 'LGA', 'BWI', 'SLC', 'SAN',
        'DCA', 'MDW', 'IAD', 'TPA', 'PDX', 'STL'
    ]
    
    def __init__(self):
        pass
    
    def generate_flight_id(self, carrier, flight_num):
        """Generate flight ID"""
        return f"{carrier}{flight_num}"
    
    def generate_time(self, base_hour=None):
        """Generate a time string"""
        if base_hour is None:
            hour = random.randint(0, 23)
        else:
            hour = base_hour
        minute = random.randint(0, 59)
        return f"{hour:02d}:{minute:02d}:00"
    
    def generate_flight(self, flight_num, date_str):
        """Generate a single flight record"""
        carrier = random.choice(self.CARRIERS)
        origin = random.choice(self.AIRPORTS)
        destination = random.choice([a for a in self.AIRPORTS if a != origin])
        
        departure_hour = random.randint(5, 22)
        departure_time = self.generate_time(departure_hour)
        
        # Distance affects duration
        distance = random.randint(200, 3000)
        base_duration = distance // 8  # Rough approximation
        duration = base_duration + random.randint(-20, 40)
        
        # Calculate arrival time (simplified)
        arrival_hour = (departure_hour + duration // 60) % 24
        arrival_time = self.generate_time(arrival_hour)
        
        # Delays and cancellations
        cancelled = random.random() < 0.02  # 2% cancellation rate
        if cancelled:
            delay = 0
        else:
            # Most flights on time, some delayed
            if random.random() < 0.7:
                delay = 0
            else:
                delay = random.randint(15, 180)
        
        # Price based on distance and other factors
        base_price = distance * 0.15 + random.uniform(50, 150)
        price = round(base_price, 2)
        
        return {
            'flight_id': self.generate_flight_id(carrier, flight_num),
            'carrier': carrier,
            'origin': origin,
            'destination': destination,
            'departure_time': departure_time,
            'arrival_time': arrival_time,
            'duration_minutes': duration,
            'distance_miles': distance,
            'delay_minutes': delay,
            'cancelled': cancelled,
            'price': price
        }
    
    def generate_daily_data(self, date, num_flights=1000):
        """Generate flight data for a single day"""
        date_str = date.strftime('%Y-%m-%d')
        flights = []
        
        for i in range(num_flights):
            flight = self.generate_flight(1000 + i, date_str)
            flights.append(flight)
        
        return flights
    
    def save_to_csv(self, flights, output_path):
        """Save flights to CSV file"""
        if not flights:
            print("No flights to save")
            return
        
        # Ensure directory exists
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        fieldnames = [
            'flight_id', 'carrier', 'origin', 'destination',
            'departure_time', 'arrival_time', 'duration_minutes',
            'distance_miles', 'delay_minutes', 'cancelled', 'price'
        ]
        
        with open(output_path, 'w', newline='') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(flights)
        
        print(f"Generated {len(flights)} flights -> {output_path}")
    
    def generate_date_range(self, start_date, end_date, flights_per_day, output_dir):
        """Generate data for a range of dates"""
        current_date = start_date
        
        while current_date <= end_date:
            date_str = current_date.strftime('%Y-%m-%d')
            flights = self.generate_daily_data(current_date, flights_per_day)
            
            # Create partitioned path
            output_path = os.path.join(
                output_dir,
                f"date={date_str}",
                f"flights_{date_str}.csv"
            )
            
            self.save_to_csv(flights, output_path)
            current_date += timedelta(days=1)


def main():
    parser = argparse.ArgumentParser(
        description='Generate sample flight data for testing'
    )
    parser.add_argument(
        '--start-date',
        default='2024-01-01',
        help='Start date (YYYY-MM-DD)'
    )
    parser.add_argument(
        '--end-date',
        default='2024-01-07',
        help='End date (YYYY-MM-DD)'
    )
    parser.add_argument(
        '--flights-per-day',
        type=int,
        default=1000,
        help='Number of flights per day'
    )
    parser.add_argument(
        '--output-dir',
        default='./sample-data/flights',
        help='Output directory for CSV files'
    )
    
    args = parser.parse_args()
    
    start_date = datetime.strptime(args.start_date, '%Y-%m-%d')
    end_date = datetime.strptime(args.end_date, '%Y-%m-%d')
    
    generator = FlightDataGenerator()
    generator.generate_date_range(
        start_date,
        end_date,
        args.flights_per_day,
        args.output_dir
    )
    
    print(f"\nSample data generation complete!")
    print(f"Data saved to: {args.output_dir}")


if __name__ == '__main__':
    main()
