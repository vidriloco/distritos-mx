from django.core.management.base import BaseCommand
from world.models.felony import Felony
import os

class Command(BaseCommand):
    help = 'Loads felony data from a CSV file'

    def add_arguments(self, parser):
        parser.add_argument(
            '--path-to-file',
            type=str,
            help='Path to the CSV file',
            default='data/fgj/carpetas.csv'
        )

    def handle(self, *args, **options):
        file_path = os.path.abspath('data/fgj/carpetas.csv')

        if not os.path.exists(file_path):
            self.stdout.write(self.style.ERROR(f'File not found: {file_path}'))
            return

        if not file_path.endswith('.csv'):
            self.stdout.write(self.style.ERROR('File must be a CSV file'))
            return

        # Clear existing data
        Felony.objects.all().delete()
        self.stdout.write(self.style.SUCCESS('Deleted all existing felony records'))

        # Load new data
        try:
            count = Felony.load_from_csv(file_path)
            self.stdout.write(self.style.SUCCESS(f'Successfully loaded {count} felony records'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Error loading data: {str(e)}')) 