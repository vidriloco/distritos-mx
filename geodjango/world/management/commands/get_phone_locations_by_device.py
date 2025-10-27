from django.core.management.base import BaseCommand
from world.models import PhoneLocation
import json
import os
from datetime import datetime


class Command(BaseCommand):
    help = 'Get PhoneLocation records for a specific device_id and generate GeoJSON file'

    def add_arguments(self, parser):
        parser.add_argument(
            'device_id',
            type=str,
            help='Device ID to search for PhoneLocation records'
        )
        parser.add_argument(
            '--output',
            type=str,
            help='Output file path for GeoJSON (default: device_locations_{device_id}.geojson)',
            default=None
        )

    def handle(self, *args, **options):
        device_id = options['device_id']
        output_file = options['output']
        
        records = PhoneLocation.objects.filter(device_id=device_id)
        
        self.stdout.write(f'Found {records.count()} PhoneLocation records for device_id: {device_id}')
        
        if records.count() == 0:
            self.stdout.write(self.style.WARNING('No records found for this device_id'))
            return
        
        # Generate GeoJSON
        geojson_data = {
            "type": "FeatureCollection",
            "features": []
        }
        
        for record in records:
            feature = {
                "type": "Feature",
                "geometry": {
                    "type": "Point",
                    "coordinates": [record.longitude, record.latitude]
                },
                "properties": {
                    "id": record.id,
                    "device_id": record.device_id,
                    "device_os": record.device_os,
                    "timestamp": record.timestamp,
                    "created_at": record.created_at.isoformat(),
                    "horizontal_accuracy": record.horizontal_accuracy,
                    "ip_address": record.ip_address,
                    "os_version": record.os_version,
                    "country": record.country,
                    "geohash": record.geohash,
                    "source_id": record.source_id,
                    "publisher_id": record.publisher_id,
                    "app_id": record.app_id,
                    "location_context": record.location_context,
                    "consent": record.consent,
                    "quad_id": record.quad_id,
                    "is_within_cdmx": record.is_within_cdmx
                }
            }
            geojson_data["features"].append(feature)
        
        # Set output file path
        if not output_file:
            timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = f"device_locations_{device_id}_{timestamp_str}.geojson"
        
        # Write GeoJSON file
        try:
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(geojson_data, f, indent=2, ensure_ascii=False)
            
            self.stdout.write(
                self.style.SUCCESS(f'GeoJSON file created successfully: {output_file}')
            )
            self.stdout.write(f'File contains {len(geojson_data["features"])} location points')
            
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Error writing GeoJSON file: {str(e)}')
            )
