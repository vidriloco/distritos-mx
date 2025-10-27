from django.db import models
from django.contrib.gis.db import models as gis_models
from django.contrib.gis.geos import Point
import json


class HomeEval(models.Model):
    """
    Model representing home evaluation data from Veraset dataset.
    Contains device advertising IDs with associated location and network information.
    """
    
    # Primary identification
    ad_id = models.UUIDField(primary_key=True, help_text="Unique advertising identifier")
    id_type = models.CharField(max_length=10, blank=True, null=True, help_text="Type of ID (if specified)")
    
    # Geographic information
    iso_country_code = models.CharField(max_length=2, blank=True, null=True, help_text="ISO 2-letter country code")
    country = models.CharField(max_length=100, help_text="Country name")
    region = models.CharField(max_length=100, blank=True, null=True, help_text="Region/state name")
    city = models.CharField(max_length=100, blank=True, null=True, help_text="City name")
    zipcode = models.CharField(max_length=20, blank=True, null=True, help_text="ZIP/postal code")
    census_block_group = models.CharField(max_length=50, blank=True, null=True, help_text="Census block group identifier")
    
    # Network information (stored as JSON arrays)
    ip_addresses = models.JSONField(default=list, help_text="List of IP addresses associated with the device")
    wifi_ssids = models.JSONField(default=list, help_text="List of WiFi SSIDs")
    wifi_bssids = models.JSONField(default=list, help_text="List of WiFi BSSIDs")
    poi_ids = models.JSONField(default=list, help_text="List of Point of Interest IDs")
    
    # Location encoding
    geohash_5 = models.CharField(max_length=5, blank=True, null=True, help_text="5-character geohash for location")
    
    # Date information
    date = models.DateField(help_text="Date of the evaluation")
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True, help_text="When this record was created in our system")
    updated_at = models.DateTimeField(auto_now=True, help_text="When this record was last updated")
    
    class Meta:
        db_table = 'home_eval'
        verbose_name = 'Home Evaluation'
        verbose_name_plural = 'Home Evaluations'
        indexes = [
            models.Index(fields=['ad_id']),
            models.Index(fields=['iso_country_code']),
            models.Index(fields=['country']),
            models.Index(fields=['region']),
            models.Index(fields=['city']),
            models.Index(fields=['date']),
            models.Index(fields=['geohash_5']),
            models.Index(fields=['created_at']),
        ]
        ordering = ['-date', 'ad_id']
    
    def __str__(self):
        city_str = self.city if self.city else "Unknown City"
        country_str = self.country if self.country else "Unknown Country"
        return f"{self.ad_id} - {city_str}, {country_str} ({self.date})"
    
    @property
    def location_description(self):
        """Return a formatted location description"""
        parts = [self.city, self.region, self.country]
        return ", ".join(filter(None, parts)) if any(parts) else "Unknown Location"
    
    @property
    def has_ip_addresses(self):
        """Check if device has associated IP addresses"""
        return bool(self.ip_addresses and len(self.ip_addresses) > 0)
    
    @property
    def has_wifi_data(self):
        """Check if device has WiFi information"""
        return bool((self.wifi_ssids and len(self.wifi_ssids) > 0) or 
                   (self.wifi_bssids and len(self.wifi_bssids) > 0))
    
    @property
    def has_poi_data(self):
        """Check if device has Point of Interest data"""
        return bool(self.poi_ids and len(self.poi_ids) > 0)
    
    @property
    def ip_count(self):
        """Return the number of IP addresses"""
        return len(self.ip_addresses) if self.ip_addresses else 0
    
    @property
    def wifi_count(self):
        """Return the number of WiFi networks"""
        ssid_count = len(self.wifi_ssids) if self.wifi_ssids else 0
        bssid_count = len(self.wifi_bssids) if self.wifi_bssids else 0
        return max(ssid_count, bssid_count)
    
    @property
    def poi_count(self):
        """Return the number of POIs"""
        return len(self.poi_ids) if self.poi_ids else 0
    
    @staticmethod
    def get_by_country(country_code):
        """Get all records for a specific country"""
        return HomeEval.objects.filter(iso_country_code=country_code)
    
    @staticmethod
    def get_by_city(city_name):
        """Get all records for a specific city"""
        return HomeEval.objects.filter(city__iexact=city_name)
    
    @staticmethod
    def get_by_date_range(start_date, end_date):
        """Get all records within a date range"""
        return HomeEval.objects.filter(date__range=[start_date, end_date])
    
    @staticmethod
    def get_by_geohash_prefix(prefix):
        """Get all records with geohash starting with prefix"""
        return HomeEval.objects.filter(geohash_5__startswith=prefix)
    
    def get_geohash_neighbors(self):
        """Get records with similar geohash (neighboring locations)"""
        if len(self.geohash_5) >= 4:
            prefix = self.geohash_5[:4]
            return HomeEval.objects.filter(geohash_5__startswith=prefix).exclude(ad_id=self.ad_id)
        return HomeEval.objects.none()
    
    def save(self, *args, **kwargs):
        # Ensure JSON fields are properly formatted
        if isinstance(self.ip_addresses, str):
            try:
                self.ip_addresses = json.loads(self.ip_addresses)
            except json.JSONDecodeError:
                self.ip_addresses = []
        
        if isinstance(self.wifi_ssids, str):
            try:
                self.wifi_ssids = json.loads(self.wifi_ssids)
            except json.JSONDecodeError:
                self.wifi_ssids = []
        
        if isinstance(self.wifi_bssids, str):
            try:
                self.wifi_bssids = json.loads(self.wifi_bssids)
            except json.JSONDecodeError:
                self.wifi_bssids = []
        
        if isinstance(self.poi_ids, str):
            try:
                self.poi_ids = json.loads(self.poi_ids)
            except json.JSONDecodeError:
                self.poi_ids = []
        
        super().save(*args, **kwargs)
