"""
Django Management Command: Convert Parquet to CSV

This command converts parquet files to CSV format, either from the concatenated
files or directly from the original parquet files.

Usage:
    python manage.py convert_parquet_to_csv [--input-dir INPUT_DIR] [--output-dir OUTPUT_DIR] [--source {concatenated,original}]

Options:
    --input-dir: Directory containing parquet files (default: ./concatenated_home_eval)
    --output-dir: Directory to save CSV files (default: ./csv_output)
    --source: Source of parquet files - 'concatenated' or 'original' (default: concatenated)
"""

import os
import glob
from pathlib import Path
import pandas as pd
from typing import List, Optional
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = 'Convert parquet files to CSV format'

    def find_parquet_files(self, directory: str) -> List[str]:
        """Find all parquet files in a directory."""
        pattern = os.path.join(directory, "*.parquet")
        files = glob.glob(pattern)
        return sorted(files)

    def convert_parquet_to_csv(self, parquet_path: str, csv_path: str) -> bool:
        """
        Convert a single parquet file to CSV.
        
        Args:
            parquet_path: Path to the parquet file
            csv_path: Output CSV file path
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            self.stdout.write(f"Converting {parquet_path} to {csv_path}")
            
            # Read parquet file
            df = pd.read_parquet(parquet_path)
            
            # Create output directory if it doesn't exist
            os.makedirs(os.path.dirname(csv_path), exist_ok=True)
            
            # Save as CSV
            df.to_csv(csv_path, index=False)
            
            self.stdout.write(f"✓ Successfully converted {len(df)} rows to {csv_path}")
            return True
            
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"Error converting {parquet_path}: {e}"))
            return False


    def process_concatenated_files(self, input_dir: str, output_dir: str) -> None:
        """
        Process concatenated parquet files (one file per date).
        
        Args:
            input_dir: Directory containing concatenated parquet files
            output_dir: Output directory for CSV files
        """
        parquet_files = self.find_parquet_files(input_dir)
        
        if not parquet_files:
            self.stdout.write(self.style.WARNING(f"No parquet files found in {input_dir}"))
            return
        
        self.stdout.write(f"Processing {len(parquet_files)} concatenated parquet files")
        
        for parquet_file in parquet_files:
            # Create CSV filename
            filename = os.path.basename(parquet_file)
            csv_filename = filename.replace('.parquet', '.csv')
            csv_path = os.path.join(output_dir, csv_filename)
            
            # Convert to CSV
            success = self.convert_parquet_to_csv(parquet_file, csv_path)
            
            if success:
                self.stdout.write(self.style.SUCCESS(f"✓ Successfully processed {filename}"))
            else:
                self.stdout.write(self.style.ERROR(f"✗ Failed to process {filename}"))


    def process_original_files(self, base_dir: str, output_dir: str) -> None:
        """
        Process original parquet files (multiple files per date directory).
        
        Args:
            base_dir: Base directory containing the original parquet files
            output_dir: Output directory for CSV files
        """
        # Find all date directories
        date_dirs = []
        for dataset in ['home_eval', 'movement_eval']:
            dataset_path = os.path.join(base_dir, dataset)
            if os.path.exists(dataset_path):
                dates = [d for d in os.listdir(dataset_path) 
                        if os.path.isdir(os.path.join(dataset_path, d)) and d.startswith('date=')]
                for date in dates:
                    date_dirs.append((dataset, date, os.path.join(dataset_path, date)))
        
        if not date_dirs:
            self.stdout.write(self.style.WARNING("No date directories found"))
            return
        
        self.stdout.write(f"Processing {len(date_dirs)} date directories")
        
        for dataset, date, date_path in date_dirs:
            self.stdout.write(f"Processing {dataset}/{date}")
            
            # Find all parquet files in this date directory
            parquet_files = self.find_parquet_files(date_path)
            
            if not parquet_files:
                self.stdout.write(self.style.WARNING(f"No parquet files found in {date_path}"))
                continue
            
            # Create output subdirectory for this date
            date_output_dir = os.path.join(output_dir, f"{dataset}_{date.replace('date=', '')}")
            
            # Convert each parquet file to CSV
            for i, parquet_file in enumerate(parquet_files):
                filename = os.path.basename(parquet_file)
                csv_filename = filename.replace('.parquet', '.csv')
                csv_path = os.path.join(date_output_dir, csv_filename)
                
                success = self.convert_parquet_to_csv(parquet_file, csv_path)
                
                if success:
                    self.stdout.write(f"✓ Converted {filename}", ending='')
                else:
                    self.stdout.write(self.style.ERROR(f"✗ Failed to convert {filename}"))
            
            self.stdout.write(self.style.SUCCESS(f"✓ Completed {dataset}/{date} ({len(parquet_files)} files)"))


    def add_arguments(self, parser):
        parser.add_argument(
            '--input-dir',
            default='./concatenated_home_eval',
            help='Directory containing parquet files (default: ./concatenated_home_eval)'
        )
        parser.add_argument(
            '--output-dir',
            default='./csv_output',
            help='Output directory for CSV files (default: ./csv_output)'
        )
        parser.add_argument(
            '--source',
            choices=['concatenated', 'original'],
            default='concatenated',
            help='Source of parquet files (default: concatenated)'
        )
        parser.add_argument(
            '--base-dir',
            default='.',
            help='Base directory for original files (default: current directory)'
        )

    def handle(self, *args, **options):
        """Main function to orchestrate the conversion process."""
        # Convert to absolute paths
        input_dir = os.path.abspath(options['input_dir'])
        output_dir = os.path.abspath(options['output_dir'])
        base_dir = os.path.abspath(options['base_dir'])
        
        self.stdout.write(f"Input directory: {input_dir}")
        self.stdout.write(f"Output directory: {output_dir}")
        self.stdout.write(f"Source: {options['source']}")
        
        # Create output directory
        os.makedirs(output_dir, exist_ok=True)
        
        # Process files based on source type
        if options['source'] == 'concatenated':
            if not os.path.exists(input_dir):
                self.stdout.write(self.style.ERROR(f"Input directory not found: {input_dir}"))
                return
            
            self.process_concatenated_files(input_dir, output_dir)
        else:  # original
            self.process_original_files(base_dir, output_dir)
        
        self.stdout.write(self.style.SUCCESS("Conversion process completed!"))
