import pytz
from datetime import datetime, timedelta
from django.core.management.base import BaseCommand
from django.db import transaction
from world.models import PhoneLocation


class Command(BaseCommand):
    help = 'Delete PhoneLocation records for a specific date'

    def add_arguments(self, parser):
        parser.add_argument(
            'date',
            type=str,
            help='Date to delete records for (format: YYYY-MM-DD)'
        )
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Show what would be deleted without actually deleting'
        )
        parser.add_argument(
            '--confirm',
            action='store_true',
            help='Skip confirmation prompt (use with caution)'
        )
        parser.add_argument(
            '--timezone',
            type=str,
            default='America/Mexico_City',
            help='Timezone for date interpretation (default: America/Mexico_City)'
        )

    def handle(self, *args, **options):
        date_str = options['date']
        dry_run = options['dry_run']
        confirm = options['confirm']
        timezone_str = options['timezone']
        
        try:
            # Parse the date string
            target_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            self.stdout.write(
                self.style.ERROR(f'Invalid date format: {date_str}. Use YYYY-MM-DD format.')
            )
            return
        
        # Get timezone
        try:
            tz = pytz.timezone(timezone_str)
        except pytz.exceptions.UnknownTimeZoneError:
            self.stdout.write(
                self.style.ERROR(f'Invalid timezone: {timezone_str}')
            )
            return
        
        # Calculate timestamp range for the entire day
        start_datetime = tz.localize(datetime.combine(target_date, datetime.min.time()))
        end_datetime = tz.localize(datetime.combine(target_date, datetime.max.time()))
        
        # Convert to Unix timestamps
        start_timestamp = int(start_datetime.timestamp())
        end_timestamp = int(end_datetime.timestamp())
        
        self.stdout.write(f'Looking for PhoneLocation records between:')
        self.stdout.write(f'  Start: {start_datetime} (timestamp: {start_timestamp})')
        self.stdout.write(f'  End: {end_datetime} (timestamp: {end_timestamp})')
        
        # Find records in the date range
        records_to_delete = PhoneLocation.objects.filter(
            timestamp__gte=start_timestamp,
            timestamp__lt=end_timestamp
        )
        
        count = records_to_delete.count()
        
        if count == 0:
            self.stdout.write(
                self.style.WARNING(f'No PhoneLocation records found for date {date_str}')
            )
            return
        
        self.stdout.write(f'Found {count} PhoneLocation records for date {date_str}')
        
        if dry_run:
            self.stdout.write(
                self.style.WARNING('DRY RUN: Would delete the following records:')
            )
            # Show sample of records that would be deleted
            sample_records = records_to_delete[:10]
            for record in sample_records:
                record_datetime = datetime.fromtimestamp(record.timestamp, tz)
                self.stdout.write(
                    f'  - {record.device_id} | {record_datetime} | '
                    f'({record.latitude}, {record.longitude})'
                )
            if count > 10:
                self.stdout.write(f'  ... and {count - 10} more records')
            return
        
        # Confirmation prompt
        if not confirm:
            response = input(f'Are you sure you want to delete {count} records? (yes/no): ')
            if response.lower() not in ['yes', 'y']:
                self.stdout.write('Operation cancelled.')
                return
        
        # Delete records in batches to avoid memory issues
        batch_size = 1000
        deleted_count = 0
        
        self.stdout.write(f'Deleting records in batches of {batch_size}...')
        
        with transaction.atomic():
            while True:
                # Get IDs of records to delete in this batch
                batch_ids = list(records_to_delete.values_list('id', flat=True)[:batch_size])
                
                if not batch_ids:
                    break
                
                # Delete the batch by filtering on IDs
                batch_count = PhoneLocation.objects.filter(id__in=batch_ids).delete()[0]
                deleted_count += batch_count
                
                self.stdout.write(f'Deleted {deleted_count}/{count} records...')
        
        self.stdout.write(
            self.style.SUCCESS(
                f'Successfully deleted {deleted_count} PhoneLocation records for date {date_str}'
            )
        )
