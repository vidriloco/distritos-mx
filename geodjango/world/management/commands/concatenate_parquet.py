"""
Django Management Command: Concatenate Parquet Files

This command concatenates all parquet files within each date directory
for both home_eval and movement_eval datasets.

Usage:
    python manage.py concatenate_parquet [--output-dir OUTPUT_DIR] [--dataset DATASET]

Options:
    --output-dir: Directory to save concatenated files (default: ./concatenated)
    --dataset: Specific dataset to process (home_eval, movement_eval, or all)
"""

import os
import glob
from pathlib import Path
import pandas as pd
from typing import List, Optional
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = 'Concatenate parquet files by date directory'

    def find_parquet_files(self, directory: str) -> List[str]:
        """Find all parquet files in a directory."""
        pattern = os.path.join(directory, "*.parquet")
        files = glob.glob(pattern)
        return sorted(files)


    def concatenate_parquet_files(self, file_paths: List[str], output_path: str) -> bool:
        """
        Concatenate multiple parquet files into a single file.
        
        Args:
            file_paths: List of parquet file paths to concatenate
            output_path: Output file path for concatenated data
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            if not file_paths:
                self.stdout.write(self.style.WARNING(f"No parquet files found to concatenate"))
                return False
                
            self.stdout.write(f"Concatenating {len(file_paths)} parquet files to {output_path}")
            
            # Read all parquet files and concatenate them
            dataframes = []
            for file_path in file_paths:
                try:
                    df = pd.read_parquet(file_path)
                    dataframes.append(df)
                    self.stdout.write(f"Loaded {file_path}: {len(df)} rows", ending='')
                except Exception as e:
                    self.stdout.write(self.style.ERROR(f"Error reading {file_path}: {e}"))
                    continue
            
            if not dataframes:
                self.stdout.write(self.style.ERROR("No valid parquet files could be read"))
                return False
            
            # Concatenate all dataframes
            concatenated_df = pd.concat(dataframes, ignore_index=True)
            
            # Create output directory if it doesn't exist
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            
            # Save concatenated dataframe
            concatenated_df.to_parquet(output_path, index=False)
            
            self.stdout.write(f"Successfully concatenated {len(concatenated_df)} rows to {output_path}")
            return True
            
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"Error concatenating files: {e}"))
            return False


    def process_dataset(self, base_dir: str, dataset_name: str, output_dir: str) -> None:
        """
        Process all date directories for a specific dataset.
        
        Args:
            base_dir: Base directory containing the dataset
            dataset_name: Name of the dataset (home_eval or movement_eval)
            output_dir: Output directory for concatenated files
        """
        dataset_path = os.path.join(base_dir, dataset_name)
        
        if not os.path.exists(dataset_path):
            self.stdout.write(self.style.WARNING(f"Dataset directory not found: {dataset_path}"))
            return
        
        # Find all date directories
        date_dirs = [d for d in os.listdir(dataset_path) 
                     if os.path.isdir(os.path.join(dataset_path, d)) and d.startswith('date=')]
        
        if not date_dirs:
            self.stdout.write(self.style.WARNING(f"No date directories found in {dataset_path}"))
            return
        
        self.stdout.write(f"Processing {len(date_dirs)} date directories for {dataset_name}")
        
        for date_dir in sorted(date_dirs):
            date_path = os.path.join(dataset_path, date_dir)
            self.stdout.write(f"Processing {date_dir}")
            
            # Find all parquet files in this date directory
            parquet_files = self.find_parquet_files(date_path)
            
            if not parquet_files:
                self.stdout.write(self.style.WARNING(f"No parquet files found in {date_path}"))
                continue
            
            # Create output filename
            output_filename = f"{dataset_name}_{date_dir.replace('date=', '')}.parquet"
            output_path = os.path.join(output_dir, output_filename)
            
            # Concatenate files
            success = self.concatenate_parquet_files(parquet_files, output_path)
            
            if success:
                self.stdout.write(self.style.SUCCESS(f"✓ Successfully processed {date_dir}"))
            else:
                self.stdout.write(self.style.ERROR(f"✗ Failed to process {date_dir}"))


    def add_arguments(self, parser):
        parser.add_argument(
            '--output-dir',
            default='./concatenated',
            help='Output directory for concatenated files (default: ./concatenated)'
        )
        parser.add_argument(
            '--dataset',
            choices=['home_eval', 'movement_eval', 'all'],
            default='all',
            help='Dataset to process (default: all)'
        )
        parser.add_argument(
            '--base-dir',
            default='.',
            help='Base directory containing the datasets (default: current directory)'
        )

    def handle(self, *args, **options):
        """Main function to orchestrate the concatenation process."""
        # Convert to absolute paths
        base_dir = os.path.abspath(options['base_dir'])
        output_dir = os.path.abspath(options['output_dir'])
        
        self.stdout.write(f"Base directory: {base_dir}")
        self.stdout.write(f"Output directory: {output_dir}")
        self.stdout.write(f"Processing dataset: {options['dataset']}")
        
        # Create output directory
        os.makedirs(output_dir, exist_ok=True)
        
        # Process datasets
        if options['dataset'] in ['home_eval', 'all']:
            self.stdout.write("Processing home_eval dataset...")
            self.process_dataset(base_dir, 'home_eval', output_dir)
        
        if options['dataset'] in ['movement_eval', 'all']:
            self.stdout.write("Processing movement_eval dataset...")
            self.process_dataset(base_dir, 'movement_eval', output_dir)
        
        self.stdout.write(self.style.SUCCESS("Concatenation process completed!"))
