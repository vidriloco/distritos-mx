from django.db import models
from django.contrib.gis.db import models as gis_models
from django.contrib.gis.geos import Point
import csv
from datetime import datetime
from datetime import timezone, timedelta


def safe_int(value, default=0):
    """Convert value to integer, return default if conversion fails."""
    try:
        return int(value)
    except (ValueError, TypeError):
        return default


def safe_float(value, default=0.0):
    """Convert value to float, return default if conversion fails."""
    try:
        return float(value)
    except (ValueError, TypeError):
        return default

class Felony(models.Model):
    # Date and time fields for when the case was opened
    start_year = models.IntegerField()
    start_month = models.CharField(max_length=20)
    start_date = models.DateField()
    start_time = models.TimeField()

    # Date and time fields for when the crime occurred
    crime_year = models.FloatField()
    crime_month = models.CharField(max_length=20)
    crime_date = models.DateField()
    crime_time = models.TimeField()
    crime_date_time = models.DateTimeField()

    # Crime details
    crime_type = models.CharField(max_length=255)
    crime_category = models.CharField(max_length=255)
    jurisdiction = models.CharField(max_length=255, blank=True, null=True)
    prosecutor_office = models.CharField(max_length=255)
    agency = models.CharField(max_length=50)
    investigation_unit = models.CharField(max_length=50)

    # Location details
    neighborhood = models.CharField(max_length=255)
    neighborhood_catalog = models.CharField(max_length=255)
    borough = models.CharField(max_length=255)
    borough_catalog = models.CharField(max_length=255)
    municipality = models.CharField(max_length=255)
    
    # Geographic coordinates
    location = gis_models.PointField(geography=True, srid=4326)

    # Static lists of crime types
    PUBLIC_TRANSPORT_THEFT_TYPES = [
        "ROBO A PASAJERO A BORDO DE METRO CON VIOLENCIA", 
        "ROBO A PASAJERO A BORDO DE METRO SIN VIOLENCIA", 
        "ROBO A PASAJERO A BORDO DE METROBUS CON VIOLENCIA", 
        "ROBO A PASAJERO A BORDO DE METROBUS SIN VIOLENCIA", 
        "ROBO A PASAJERO A BORDO DE PESERO COLECTIVO CON VIOLENCIA", 
        "ROBO A PASAJERO A BORDO DE PESERO COLECTIVO SIN VIOLENCIA", 
        "ROBO A PASAJERO A BORDO DE PESERO Y VEHICULO CON VIOLENCIA", 
        "ROBO A PASAJERO A BORDO DE TRANSPORTE PÚBLICO CON VIOLENCIA", 
        "ROBO A PASAJERO A BORDO DE TRANSPORTE PÚBLICO SIN VIOLENCIA", 
        "ROBO A PASAJERO EN AUTOBUS FORANEO SIN VIOLENCIA", 
        "ROBO A PASAJERO EN AUTOBÚS FORÁNEO CON VIOLENCIA", 
        "ROBO A PASAJERO EN ECOBUS CON VIOLENCIA", 
        "ROBO A PASAJERO EN ECOBUS SIN VIOLENCIA",
        "ROBO A PASAJERO EN RTP CON VIOLENCIA",
        "ROBO A PASAJERO EN RTP SIN VIOLENCIA",
        "ROBO A PASAJERO EN TREN LIGERO CON VIOLENCIA",
        "ROBO A PASAJERO EN TREN LIGERO SIN VIOLENCIA",
        "ROBO A PASAJERO EN TREN SUBURBANO CON VIOLENCIA",
        "ROBO A PASAJERO EN TREN SUBURBANO SIN VIOLENCIA",
        "ROBO A PASAJERO EN TROLEBUS CON VIOLENCIA",
        "ROBO A PASAJERO EN TROLEBUS SIN VIOLENCIA",
        "ROBO A PASAJERO A BORDO DE TAXI SIN VIOLENCIA",
        "ROBO A PASAJERO A BORDO DE TAXI CON VIOLENCIA",
        "ROBO A PASAJERO / CONDUCTOR DE TAXI CON VIOLENCIA",
        "ROBO A PASAJERO / CONDUCTOR DE TAXI SIN VIOLENCIA",
        "ROBO A TRANSEUNTE A BORDO DE TAXI PUBLICO Y PRIVADO SIN VIOLENCIA",
        "ROBO A TRANSEUNTE A BORDO DE TAXI PÚBLICO Y PRIVADO CON VIOLENCIA",
        "ROBO A TRANSEUNTE CONDUCTOR DE TAXI PUBLICO Y PRIVADO CON VIOLENCIA",
        "ROBO A PASAJERO / CONDUCTOR DE TAXI CON VIOLENCIA",
        "ROBO A PASAJERO / CONDUCTOR DE VEHICULO CON VIOLENCIA",
        "ROBO A PASAJERO A BORDO DE CABLEBUS CON VIOLENCIA",
        "ROBO A PASAJERO A BORDO DE CABLEBUS SIN VIOLENCIA",
        "ROBO A TRANSEUNTE EN TERMINAL DE PASAJEROS CON VIOLENCIA"
    ]

    SEXUAL_ABUSE_TYPES = [
        "ABUSO SEXUAL",
        "VIOLACION",
        "TENTATIVA DE VIOLACION",
        "VIOLACION EQUIPARADA",
        "VIOLACION EQUIPARADA POR CONOCIDO",
        "VIOLACION TUMULTUARIA",
        "VIOLACION TUMULTUARIA EQUIPARADA",
        "VIOLACION TUMULTUARIA EQUIPARADA POR CONOCIDO",
        "PRIVACION DE LA LIBERTAD PERSONAL (REALIZAR ACTO SEXUAL)",
        "ACOSO SEXUAL",
        "ACOSO SEXUAL AGRAVADO EN CONTRA DE MENORES"
    ]

    HOUSE_ROBBERY_TYPES = [
        "ROBO A CASA HABITACION CON VIOLENCIA",
        "ROBO A CASA HABITACION SIN VIOLENCIA",
        "ROBO A CASA HABITACION Y VEHICULO CON VIOLENCIA",
        "ROBO A CASA HABITACION Y VEHICULO SIN VIOLENCIA"
    ]

    BUSINESS_ROBBERY_TYPES = [
        "ROBO A NEGOCIO (NOMINA) Y VEHICULO CON VIOLENCIA",
        "ROBO A NEGOCIO CON VIOLENCIA",
        "ROBO A NEGOCIO CON VIOLENCIA POR FARDEROS (TIENDAS DE AUTOSERVICIO)",
        "ROBO A NEGOCIO CON VIOLENCIA POR FARDEROS (TIENDAS DE CONVENIENCIA)",
        "ROBO A NEGOCIO SIN VIOLENCIA",
        "ROBO A NEGOCIO SIN VIOLENCIA POR FARDEROS",
        "ROBO A NEGOCIO SIN VIOLENCIA POR FARDEROS (TIENDAS DE AUTOSERVICIO)",
        "ROBO A NEGOCIO SIN VIOLENCIA POR FARDEROS (TIENDAS DE CONVENIENCIA)",
        "ROBO A NEGOCIO Y VEHICULO CON VIOLENCIA",
        "ROBO A NEGOCIO Y VEHICULO SIN VIOLENCIA",
        "ROBO A OFICINA PÚBLICA CON VIOLENCIA",
        "ROBO A OFICINA PÚBLICA SIN VIOLENCIA",
        "ROBO A SUCURSAL BANCARIA (ASALTO BANCARIO) CON VIOLENCIA",
        "ROBO A SUCURSAL BANCARIA (ASALTO BANCARIO) SIN VIOLENCIA",
        "ROBO A SUCURSAL BANCARIA (ASALTO BANCARIO) Y VEHICULO CON VIOLENCIA",
        "ROBO A SUCURSAL BANCARIA (ASALTO BANCARIO) Y VEHICULO SIN VIOLENCIA",
        "ROBO A SUCURSAL BANCARIA (SUPERMERCADO) CON VIOLENCIA",
        "ROBO A SUCURSAL BANCARIA (SUPERMERCADO) SIN VIOLENCIA",
        "ROBO A SUCURSAL BANCARIA DENTRO DE TIENDAS DE AUTOSERVICIO CON VIOLENCIA",
        "ROBO A SUCURSAL BANCARIA DENTRO DE TIENDAS DE AUTOSERVICIO S/V",
        "ROBO A SUCURSAL BANCARIA CON VIOLENCIA",
        "ROBO A TRANSEUNTE EN PARQUES Y MERCADOS CON VIOLENCIA",
        "ROBO A TRANSEUNTE EN RESTAURANT CON VIOLENCIA"
    ]

    class Meta:
        verbose_name = 'Felony'
        verbose_name_plural = 'Felonies'
        indexes = [
            models.Index(fields=['crime_date']),
            models.Index(fields=['crime_type']),
            models.Index(fields=['borough']),
        ]

    def __str__(self):
        return f"{self.crime_type} - {self.crime_date} - {self.borough}"

    @classmethod
    def load_from_csv(cls, file_path):
        """
        Load felony data from a CSV file into the database.
        
        Args:
            file_path (str): Path to the CSV file containing felony data
            
        Returns:
            int: Number of records loaded
        """
        records_loaded = 0
        with open(file_path, 'r', encoding='utf-8') as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                print("Processing row: ", records_loaded)
                try:
                    # Parse dates and times
                    start_date = datetime.strptime(row['fecha_inicio'], '%Y-%m-%d').date()
                    start_time = datetime.strptime(row['hora_inicio'], '%H:%M:%S').time()

                    # Create datetime in GMT-6 without conversion
                    crime_date_time = datetime.strptime(row['fecha_hecho'] + ' ' + row['hora_hecho'], '%Y-%m-%d %H:%M:%S')
                    crime_date_time = crime_date_time.replace(tzinfo=timezone(timedelta(hours=-6)))

                    crime_date = datetime.strptime(row['fecha_hecho'], '%Y-%m-%d').date()
                    crime_time = datetime.strptime(row['hora_hecho'], '%H:%M:%S').time()
                    
                    # Create Point from coordinates
                    location = Point(safe_float(row['longitud']), safe_float(row['latitud']), srid=4326)
                    
                    # Create and save the felony record
                    felony = cls(
                        start_year=safe_int(row['anio_inicio']),
                        start_month=row['mes_inicio'],
                        start_date=start_date,
                        start_time=start_time,
                        crime_year=safe_float(row['anio_hecho']),
                        crime_month=row['mes_hecho'],
                        crime_date=crime_date,
                        crime_time=crime_time,
                        crime_date_time=crime_date_time,
                        crime_type=row['delito'],
                        crime_category=row['categoria_delito'],
                        jurisdiction=row['competencia'] or None,
                        prosecutor_office=row['fiscalia'],
                        agency=row['agencia'],
                        investigation_unit=row['unidad_investigacion'],
                        neighborhood=row['colonia_hecho'],
                        neighborhood_catalog=row['colonia_catalogo'],
                        borough=row['alcaldia_hecho'],
                        borough_catalog=row['alcaldia_catalogo'],
                        municipality=row['municipio_hecho'],
                        location=location
                    )
                    felony.save()
                    records_loaded += 1
                except Exception as e:
                    print(f"Error processing row: {e}")
                    continue
                    
        return records_loaded 