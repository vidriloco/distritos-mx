import geojson
from django.core.management import BaseCommand
from django.contrib.gis.geos import Point, Polygon

# Import the models 
from world.models import GeoZone, Neighbourhood

class Command(BaseCommand):
    # Show this when the user types help
    help = "Loads geographic area data from various sources based on area type"

    def add_arguments(self, parser):
        parser.add_argument(
            '--area-type',
            type=str,
            choices=['ageb', 'neighbourhood', 'municipality'],
            required=True,
            help='Type of geographic area to import: ageb, neighbourhood, or municipality'
        )

    def handle(self, *args, **options):
        area_type = options['area_type']
        
        if area_type == 'ageb':
            self.import_agebs()
        elif area_type == 'neighbourhood':
            self.import_neighbourhoods()
        elif area_type == 'municipality':
            self.import_municipalities()
        else:
            self.stdout.write(
                self.style.ERROR(f'Unknown area type: {area_type}')
            )

    def import_agebs(self):
        """Import AGEB (Área Geoestadística Básica) data"""
        print("Remove existing geo zones data")
        GeoZone.objects.all().delete()
            
        # Show this before loading the data into the database
        print("Ingesting GeoZone data")

        for area in ["cdmx", "edomex"]:
            print(f"Processing {area}")
            
            with open(f'./data/agebs/{area}.geojson') as f:
                gj = geojson.load(f)
                features = gj['features']

                index = 0

                for feature in features:
                    index += 1
                    CVEGEO = feature['properties']['CVEGEO']
                    CVE_ENT = feature['properties']['CVE_ENT']
                    CVE_MUN = feature['properties']['CVE_MUN']
                    CVE_LOC = feature['properties']['CVE_LOC']
                    CVE_AGEB = feature['properties']['CVE_AGEB']

                    geometry = feature['geometry']['coordinates']

                    print(feature['geometry']['coordinates'])

                    try:
                        geom = Polygon(geometry[0][0])
                        
                        # Check if the geometry is valid
                        if not geom.valid:
                            print(f"Warning: Invalid geometry for feature {index} (CVEGEO: {CVEGEO}), skipping...")
                            continue
                            
                    except Exception as e:
                        print(f"Warning: Could not create geometry for feature {index} (CVEGEO: {CVEGEO}): {e}")
                        continue
                    
                    geo_zone = GeoZone(
                        CVEGEO=CVEGEO,
                        CVE_ENT=CVE_ENT,
                        CVE_MUN=CVE_MUN,
                        CVE_LOC=CVE_LOC,
                        CVE_AGEB=CVE_AGEB,
                        geometry=geom
                    )
                    geo_zone.save()
                    print(f"Processed zone: {index}")

    def import_neighbourhoods(self):
        """Import neighbourhood (colonia) data"""
        print("Remove existing neighbourhood data")
        Neighbourhood.objects.all().delete()
            
        print("Ingesting Neighbourhood data")

        with open('./data/colonias/colonias.geojson') as f:
            gj = geojson.load(f)
            features = gj['features']

            index = 0

            for feature in features:
                index += 1
                properties = feature['properties']
                
                # Extract municipality information
                municipality_code = properties['mun_code'][0] if properties['mun_code'] else ''
                municipality_name = properties['mun_name'][0] if properties['mun_name'] else ''
                
                # Extract neighbourhood information
                neighbourhood_code = properties['col_code'][0] if properties['col_code'] else ''
                neighbourhood_name = properties['col_name'][0] if properties['col_name'] else ''
                
                # Extract geometry
                geometry = feature['geometry']['coordinates']
                
                try:
                    geom = Polygon(geometry[0])
                    
                    # Check if the geometry is valid
                    if not geom.valid:
                        print(f"Warning: Invalid geometry for neighbourhood {index} ({neighbourhood_name}), skipping...")
                        continue
                        
                except Exception as e:
                    print(f"Warning: Could not create geometry for neighbourhood {index} ({neighbourhood_name}): {e}")
                    continue
                
                neighbourhood = Neighbourhood(
                    municipality_code=municipality_code,
                    municipality_name=municipality_name,
                    neighbourhood_code=neighbourhood_code,
                    neighbourhood_name=neighbourhood_name,
                    geometry=geom
                )
                neighbourhood.save()
                print(f"Processed neighbourhood: {index} - {neighbourhood_name}")

    def import_municipalities(self):
        """Import municipality data - placeholder for future implementation"""
        print("Municipality import not yet implemented")
        self.stdout.write(
            self.style.WARNING('Municipality import functionality is not yet implemented')
        )