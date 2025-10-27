from django.core.management.base import BaseCommand
from django.db.models import Count, Q
from django.utils import timezone
from django.db import connection
from datetime import datetime
import json
import os
from world.models import HomeEval, PhoneLocation


class Command(BaseCommand):
    help = 'Filter HomeEval records by date and exclude country, then join with PhoneLocation records'

    def add_arguments(self, parser):
        parser.add_argument(
            'date',
            type=str,
            help='Date to filter HomeEval records (format: YYYY-MM-DD)'
        )
        parser.add_argument(
            '--exclude-country',
            type=str,
            required=True,
            help='Country to exclude from the results'
        )
        parser.add_argument(
            '--limit',
            type=int,
            default=100,
            help='Maximum number of results to display (default: 100)'
        )
        parser.add_argument(
            '--show-details',
            action='store_true',
            help='Show detailed information for each record'
        )
        parser.add_argument(
            '--batch-size',
            type=int,
            default=1000,
            help='Batch size for processing records (default: 1000)'
        )
        parser.add_argument(
            '--use-raw-sql',
            action='store_true',
            help='Use raw SQL for better performance with large datasets'
        )
        parser.add_argument(
            '--output-dir',
            type=str,
            default='output',
            help='Directory to save GeoJSON files (default: output)'
        )
        parser.add_argument(
            '--generate-geojson',
            action='store_true',
            help='Generate GeoJSON files for each HomeEval with PhoneLocations'
        )

    def handle(self, *args, **options):
        date_str = options['date']
        exclude_country = options['exclude_country']
        limit = options['limit']
        show_details = options['show_details']
        batch_size = options['batch_size']
        use_raw_sql = options['use_raw_sql']
        output_dir = options['output_dir']
        generate_geojson = options['generate_geojson']

        # Parse the date
        try:
            filter_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            self.stdout.write(
                self.style.ERROR(f'Invalid date format: {date_str}. Use YYYY-MM-DD format.')
            )
            return

        self.stdout.write(f'Filtering HomeEval records for date: {filter_date}')
        self.stdout.write(f'Excluding country: {exclude_country}')
        self.stdout.write(f'Batch size: {batch_size}')
        self.stdout.write(f'Using raw SQL: {use_raw_sql}')
        self.stdout.write('-' * 60)

        if use_raw_sql:
            results = self.process_with_raw_sql(filter_date, exclude_country, batch_size, limit)
        else:
            results = self.process_with_orm(filter_date, exclude_country, batch_size, limit)

        # Display results
        self.stdout.write(f'HomeEval records with PhoneLocation counts (showing top {min(limit, len(results))}):')
        self.stdout.write('-' * 60)

        displayed_count = 0
        total_phone_locations_matched = 0

        for result in results:
            if displayed_count >= limit:
                break

            ad_id = result['ad_id']
            country = result['country']
            region = result['region']
            city = result['city']
            date = result['date']
            phone_count = result['phone_location_count']
            total_phone_locations_matched += phone_count

            if show_details:
                self.stdout.write(f'AD ID: {ad_id}')
                self.stdout.write(f'  Country: {country}')
                self.stdout.write(f'  Region: {region or "N/A"}')
                self.stdout.write(f'  City: {city or "N/A"}')
                self.stdout.write(f'  Date: {date}')
                self.stdout.write(f'  Phone Location Count: {phone_count}')
                self.stdout.write('-' * 40)
            else:
                self.stdout.write(
                    f'{ad_id} | {country} | {city or "N/A"} | '
                    f'{date} | {phone_count} phone locations'
                )

            displayed_count += 1

        # Summary statistics
        self.stdout.write('-' * 60)
        self.stdout.write('SUMMARY:')
        self.stdout.write(f'HomeEval records with PhoneLocation data: {len(results)}')
        self.stdout.write(f'Total phone locations matched: {total_phone_locations_matched}')
        
        if len(results) > 0:
            avg_phone_locations = total_phone_locations_matched / len(results)
            self.stdout.write(f'Average phone locations per HomeEval: {avg_phone_locations:.2f}')
            
            max_phone_locations = max(result['phone_location_count'] for result in results)
            min_phone_locations = min(result['phone_location_count'] for result in results)
            self.stdout.write(f'Max phone locations for a single HomeEval: {max_phone_locations}')
            self.stdout.write(f'Min phone locations for a single HomeEval: {min_phone_locations}')

        # Country breakdown
        self.stdout.write('\nCountry breakdown:')
        country_counts = {}
        for result in results:
            country = result['country']
            country_counts[country] = country_counts.get(country, 0) + 1
        
        for country, count in sorted(country_counts.items(), key=lambda x: x[1], reverse=True):
            self.stdout.write(f'  {country}: {count} records')

        # Generate GeoJSON files if requested
        if generate_geojson:
            self.generate_geojson_files(results, filter_date, output_dir)

        self.stdout.write(
            self.style.SUCCESS(f'\nAnalysis completed successfully!')
        )

    def process_with_raw_sql(self, filter_date, exclude_country, batch_size, limit):
        """Process using raw SQL for better performance with large datasets."""
        self.stdout.write('Using raw SQL for optimal performance...')
        
        # First, get count of HomeEval records
        count_sql = """
            SELECT COUNT(*) FROM home_eval 
            WHERE date = %s AND LOWER(country) != LOWER(%s)
        """
        
        with connection.cursor() as cursor:
            cursor.execute(count_sql, [filter_date, exclude_country])
            total_home_eval_count = cursor.fetchone()[0]
        
        self.stdout.write(f'Found {total_home_eval_count} HomeEval records matching criteria')
        
        if total_home_eval_count == 0:
            self.stdout.write(self.style.WARNING('No HomeEval records found matching the criteria'))
            return []
        
        # Get phone location counts using a single optimized query
        main_sql = """
            SELECT 
                he.ad_id,
                he.country,
                he.date,
                COUNT(pl.id) as phone_location_count
            FROM home_eval he
            LEFT JOIN phone_location pl ON he.ad_id::text = pl.device_id
            WHERE he.date = %s AND LOWER(he.country) != LOWER(%s)
            GROUP BY he.ad_id, he.country, he.date
            ORDER BY phone_location_count DESC
            LIMIT %s
        """
        
        results = []
        with connection.cursor() as cursor:
            cursor.execute(main_sql, [filter_date, exclude_country, limit])
            
            for row in cursor.fetchall():
                ad_id, country, date, phone_count = row
                results.append({
                    'ad_id': ad_id,
                    'country': country,
                    'date': date,
                    'phone_location_count': phone_count
                })
        
        # Get total phone location count
        total_sql = """
            SELECT COUNT(pl.id) 
            FROM home_eval he
            INNER JOIN phone_location pl ON he.ad_id::text = pl.device_id
            WHERE he.date = %s AND LOWER(he.country) != LOWER(%s)
        """
        
        with connection.cursor() as cursor:
            cursor.execute(total_sql, [filter_date, exclude_country])
            total_phone_location_count = cursor.fetchone()[0]
        
        self.stdout.write(f'Found {total_phone_location_count} PhoneLocation records matching the ad_ids')
        
        return results

    def process_with_orm(self, filter_date, exclude_country, batch_size, limit):
        """Process using ORM with batch processing for memory efficiency."""
        self.stdout.write('Using ORM with batch processing...')
        
        # Get count first
        total_home_eval_count = HomeEval.objects.filter(
            date=filter_date
        ).exclude(
            country__iexact=exclude_country
        ).count()
        
        self.stdout.write(f'Found {total_home_eval_count} HomeEval records matching criteria')
        
        if total_home_eval_count == 0:
            self.stdout.write(self.style.WARNING('No HomeEval records found matching the criteria'))
            return []
        
        # Process in batches to avoid memory issues
        results = []
        offset = 0
        
        while offset < total_home_eval_count and len(results) < limit:
            # Get a batch of HomeEval records
            home_eval_batch = HomeEval.objects.filter(
                date=filter_date
            ).exclude(
                country__iexact=exclude_country
            ).values('ad_id', 'country', 'region', 'city', 'date')[offset:offset + batch_size]
            
            if not home_eval_batch:
                break
            
            # Get ad_ids from this batch and convert UUIDs to strings
            ad_ids = [str(record['ad_id']) for record in home_eval_batch]
            
            # Count phone locations for this batch
            phone_location_counts = PhoneLocation.objects.filter(
                device_id__in=ad_ids
            ).values('device_id').annotate(
                phone_location_count=Count('id')
            )
            
            # Create a mapping of device_id to count
            count_map = {item['device_id']: item['phone_location_count'] for item in phone_location_counts}
            
            # Add results for this batch
            for home_eval in home_eval_batch:
                phone_count = count_map.get(str(home_eval['ad_id']), 0)
                results.append({
                    'ad_id': home_eval['ad_id'],
                    'country': home_eval['country'],
                    'region': home_eval['region'],
                    'city': home_eval['city'],
                    'date': home_eval['date'],
                    'phone_location_count': phone_count
                })
            
            offset += batch_size
            
            # Progress update
            if offset % (batch_size * 10) == 0:
                self.stdout.write(f'Processed {offset} HomeEval records...')
        
        # Sort by phone location count (descending)
        results.sort(key=lambda x: x['phone_location_count'], reverse=True)
        
        # Get total phone location count
        total_phone_location_count = PhoneLocation.objects.filter(
            device_id__in=[str(r['ad_id']) for r in results]
        ).count()
        
        self.stdout.write(f'Found {total_phone_location_count} PhoneLocation records matching the ad_ids')
        
        return results

    def generate_geojson_files(self, results, filter_date, output_dir):
        """Generate GeoJSON files for each HomeEval with PhoneLocations."""
        self.stdout.write(f'\nGenerating GeoJSON files...')
        
        # Create output directory if it doesn't exist
        os.makedirs(output_dir, exist_ok=True)
        
        files_generated = 0
        
        for result in results:
            ad_id = result['ad_id']
            phone_count = result['phone_location_count']
            
            # Skip if no phone locations
            if phone_count == 0:
                continue
            
            # Get PhoneLocation data for this HomeEval
            phone_locations = PhoneLocation.objects.filter(device_id=str(ad_id))
            
            if not phone_locations.exists():
                continue
            
            # Create GeoJSON structure
            geojson_data = {
                "type": "FeatureCollection",
                "features": []
            }
            
            # Get HomeEval data for country information
            try:
                home_eval = HomeEval.objects.get(ad_id=ad_id)
                country = home_eval.country
                iso_country_code = home_eval.iso_country_code
            except HomeEval.DoesNotExist:
                country = result.get('country', 'Unknown')
                iso_country_code = None
            
            # Add each PhoneLocation as a feature
            for phone_location in phone_locations:
                if phone_location.latitude and phone_location.longitude:
                    feature = {
                        "type": "Feature",
                        "geometry": {
                            "type": "Point",
                            "coordinates": [phone_location.longitude, phone_location.latitude]
                        },
                        "properties": {
                            "device_id": phone_location.device_id,
                            "id_type": phone_location.id_type,
                            "timestamp": phone_location.timestamp,
                            "horizontal_accuracy": phone_location.horizontal_accuracy,
                            "ip_address": phone_location.ip_address,
                            "device_os": phone_location.device_os,
                            "os_version": phone_location.os_version,
                            "country": country,
                            "iso_country_code": iso_country_code,
                            "phone_location_country": phone_location.country,
                            "geohash": phone_location.geohash,
                            "source_id": phone_location.source_id,
                            "publisher_id": phone_location.publisher_id,
                            "app_id": phone_location.app_id,
                            "is_within_cdmx": phone_location.is_within_cdmx,
                            "location_context": phone_location.location_context,
                            "consent": phone_location.consent,
                            "quad_id": phone_location.quad_id,
                            "created_at": phone_location.created_at.isoformat() if phone_location.created_at else None
                        }
                    }
                    geojson_data["features"].append(feature)
            
            # Only create file if we have features
            if geojson_data["features"]:
                # Create filename
                filename = f"{ad_id}-{filter_date}.geojson"
                filepath = os.path.join(output_dir, filename)
                
                # Write GeoJSON file
                with open(filepath, 'w', encoding='utf-8') as f:
                    json.dump(geojson_data, f, indent=2, ensure_ascii=False)
                
                files_generated += 1
                self.stdout.write(f'Generated: {filename} ({len(geojson_data["features"])} phone locations)')
        
        self.stdout.write(f'\nGeoJSON generation completed!')
        self.stdout.write(f'Generated {files_generated} GeoJSON files in {output_dir}/')
