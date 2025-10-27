import csv
import os
import json
import ast
from datetime import datetime
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone
from world.models import HomeEval


def safe_str(value, max_length=None):
    """Convert value to string, truncate if needed."""
    if value is None or value == '' or value == 'NA':
        return None
    result = str(value).strip()
    if max_length and len(result) > max_length:
        return result[:max_length]
    return result if result else None


def safe_date(value):
    """Convert value to date, return None if invalid."""
    if not value or value == '' or value == 'NA':
        return None
    
    try:
        # Try different date formats
        for fmt in ['%Y-%m-%d', '%Y/%m/%d', '%m/%d/%Y', '%d/%m/%Y']:
            try:
                return datetime.strptime(str(value), fmt).date()
            except ValueError:
                continue
        return None
    except (ValueError, TypeError):
        return None


def safe_json_list(value):
    """Convert string representation of list to actual list."""
    if not value or value == '' or value == 'NA' or value == '[]':
        return []
    
    # Handle different formats
    value = str(value).strip()
    
    # If it's already a proper JSON string
    if value.startswith('[') and value.endswith(']'):
        try:
            # Try to parse as JSON first
            return json.loads(value)
        except json.JSONDecodeError:
            # If JSON parsing fails, try ast.literal_eval
            try:
                return ast.literal_eval(value)
            except (ValueError, SyntaxError):
                pass
    
    # If it's a space-separated string in quotes
    if value.startswith("'") and value.endswith("'"):
        try:
            # Remove quotes and split by spaces
            inner = value[1:-1]  # Remove outer quotes
            return inner.split()
        except:
            pass
    
    # If it's a comma-separated string
    if ',' in value:
        try:
            # Split by comma and clean each item
            items = [item.strip().strip("'\"") for item in value.split(',')]
            return [item for item in items if item]
        except:
            pass
    
    # If it's a single item
    if value:
        return [value.strip().strip("'\"")]
    
    return []


class Command(BaseCommand):
    help = 'Import home evaluation data from CSV files in a directory'

    def add_arguments(self, parser):
        parser.add_argument(
            'directory',
            type=str,
            help='Path to the directory containing CSV files'
        )
        parser.add_argument(
            '--batch-size',
            type=int,
            default=1000,
            help='Number of records to process in each batch (default: 1000)'
        )
        parser.add_argument(
            '--clear-existing',
            action='store_true',
            help='Clear all existing home evaluation records before import'
        )
        parser.add_argument(
            '--skip-errors',
            action='store_true',
            help='Skip records with errors and continue processing'
        )
        parser.add_argument(
            '--file-pattern',
            type=str,
            default='home_eval_*.csv',
            help='File pattern to match CSV files (default: home_eval_*.csv)'
        )
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Show what would be imported without actually importing'
        )

    def handle(self, *args, **options):
        directory = options['directory']
        batch_size = options['batch_size']
        clear_existing = options['clear_existing']
        skip_errors = options['skip_errors']
        file_pattern = options['file_pattern']
        dry_run = options['dry_run']
        
        # Validate directory exists
        if not os.path.exists(directory):
            self.stdout.write(
                self.style.ERROR(f'Directory not found: {directory}')
            )
            return
        
        if not os.path.isdir(directory):
            self.stdout.write(
                self.style.ERROR(f'Path is not a directory: {directory}')
            )
            return
        
        # Find CSV files matching the pattern
        csv_files = []
        for filename in os.listdir(directory):
            if filename.endswith('.csv') and filename.startswith('home_eval_'):
                csv_files.append(os.path.join(directory, filename))
        
        if not csv_files:
            self.stdout.write(
                self.style.WARNING(f'No CSV files found in {directory} matching pattern {file_pattern}')
            )
            return
        
        csv_files.sort()  # Process files in alphabetical order
        
        self.stdout.write(f'Found {len(csv_files)} CSV files to process:')
        for csv_file in csv_files:
            self.stdout.write(f'  - {os.path.basename(csv_file)}')
        
        if dry_run:
            self.stdout.write(self.style.WARNING('DRY RUN MODE - No data will be imported'))
            return
        
        # Always clear existing records before importing
        count = HomeEval.objects.count()
        if count > 0:
            HomeEval.objects.all().delete()
            self.stdout.write(f'Cleared {count} existing records')
        else:
            self.stdout.write('No existing records to clear')
        
        # Process each CSV file
        total_processed = 0
        total_created = 0
        total_skipped = 0
        total_errors = 0
        
        for csv_file in csv_files:
            self.stdout.write(f'\nProcessing {os.path.basename(csv_file)}...')
            
            file_stats = self.process_csv_file(
                csv_file, batch_size, skip_errors
            )
            
            total_processed += file_stats['processed']
            total_created += file_stats['created']
            total_skipped += file_stats['skipped']
            total_errors += file_stats['errors']
            
            self.stdout.write(
                f'File completed: {file_stats["created"]} created, '
                f'{file_stats["skipped"]} skipped, {file_stats["errors"]} errors'
            )
        
        # Final summary
        self.stdout.write(f'\nImport completed!')
        self.stdout.write(f'Total records processed: {total_processed}')
        self.stdout.write(f'Total records created: {total_created}')
        self.stdout.write(f'Total records skipped: {total_skipped}')
        self.stdout.write(f'Total errors: {total_errors}')
        
        if total_created > 0:
            self.stdout.write(
                self.style.SUCCESS(f'Successfully imported {total_created} home evaluation records')
            )

    def process_csv_file(self, csv_file, batch_size, skip_errors):
        """Process a single CSV file and return statistics."""
        processed = 0
        created = 0
        skipped = 0
        errors = 0
        
        try:
            with open(csv_file, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                
                # Process in batches for better performance
                batch = []
                
                for row_num, row in enumerate(reader, start=2):  # Start at 2 because of header
                    try:
                        # Parse the row data
                        home_eval_data = self.parse_row(row)
                        
                        if home_eval_data is None:
                            skipped += 1
                            continue
                        
                        batch.append(home_eval_data)
                        
                        # Process batch when it reaches the batch size
                        if len(batch) >= batch_size:
                            batch_created = self.process_batch(batch)
                            created += batch_created
                            processed += len(batch)
                            batch = []
                            
                            # Progress reporting every 10k records
                            if processed % 10000 == 0:
                                self.stdout.write(f'  Processed {processed} records...')
                            
                    except Exception as e:
                        errors += 1
                        if not skip_errors:
                            self.stdout.write(
                                self.style.ERROR(f'Error processing row {row_num}: {str(e)}')
                            )
                            raise
                        else:
                            self.stdout.write(
                                self.style.WARNING(f'Error processing row {row_num}: {str(e)}')
                            )
                
                # Process remaining records in the last batch
                if batch:
                    batch_created = self.process_batch(batch)
                    created += batch_created
                    processed += len(batch)
                
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Error reading CSV file {csv_file}: {str(e)}')
            )
            raise
        
        return {
            'processed': processed,
            'created': created,
            'skipped': skipped,
            'errors': errors
        }

    def parse_row(self, row):
        """Parse a single CSV row into HomeEval data."""
        try:
            # Extract and clean the data
            ad_id = safe_str(row.get('ad_id'))
            if not ad_id:
                return None
            
            id_type = safe_str(row.get('id_type'), max_length=10)
            iso_country_code = safe_str(row.get('iso_country_code'), max_length=2)
            country = safe_str(row.get('country'), max_length=100)
            region = safe_str(row.get('region'), max_length=100)
            city = safe_str(row.get('city'), max_length=100)
            zipcode = safe_str(row.get('zipcode'), max_length=20)
            census_block_group = safe_str(row.get('census_block_group'), max_length=50)
            geohash_5 = safe_str(row.get('geohash_5'), max_length=5)
            date = safe_date(row.get('date'))
            
            # Parse JSON array fields
            ip_addresses = safe_json_list(row.get('ip_addresses'))
            wifi_ssids = safe_json_list(row.get('wifi_ssids'))
            wifi_bssids = safe_json_list(row.get('wifi_bssids'))
            poi_ids = safe_json_list(row.get('poi_ids'))
            
            # Validate required fields - only ad_id, country, and date are required
            if not all([ad_id, country, date]):
                return None
            
            return {
                'ad_id': ad_id,
                'id_type': id_type,
                'iso_country_code': iso_country_code,
                'country': country,
                'region': region,
                'city': city,
                'zipcode': zipcode,
                'census_block_group': census_block_group,
                'ip_addresses': ip_addresses,
                'geohash_5': geohash_5,
                'wifi_ssids': wifi_ssids,
                'wifi_bssids': wifi_bssids,
                'poi_ids': poi_ids,
                'date': date,
            }
            
        except Exception as e:
            raise Exception(f"Error parsing row: {str(e)}")

    def process_batch(self, batch):
        """Process a batch of records using bulk operations."""
        created_count = 0
        
        try:
            with transaction.atomic():
                # Use bulk_create for better performance
                home_evals = []
                for data in batch:
                    home_eval = HomeEval(**data)
                    home_evals.append(home_eval)
                
                # Bulk create the records
                HomeEval.objects.bulk_create(home_evals, ignore_conflicts=True)
                created_count = len(home_evals)
                
        except Exception as e:
            # If bulk operation fails, try individual inserts
            self.stdout.write(
                self.style.WARNING(f'Bulk operation failed, trying individual inserts: {str(e)}')
            )
            
            for data in batch:
                try:
                    HomeEval.objects.get_or_create(
                        ad_id=data['ad_id'],
                        defaults=data
                    )
                    created_count += 1
                except Exception as individual_error:
                    self.stdout.write(
                        self.style.WARNING(f'Failed to create individual record: {str(individual_error)}')
                    )
        
        return created_count
