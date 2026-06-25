"""
Management command: python manage.py load_products
Loads products_data.csv into the database.
"""
import csv
import os
from django.core.management.base import BaseCommand
from products.models import Product


class Command(BaseCommand):
    help = 'Load products from products_data.csv into the database'

    def add_arguments(self, parser):
        parser.add_argument(
            '--csv',
            type=str,
            default='products_data.csv',
            help='Path to the CSV file (default: products_data.csv)',
        )

    def handle(self, *args, **options):
        csv_path = options['csv']
        if not os.path.exists(csv_path):
            self.stderr.write(self.style.ERROR(f'File not found: {csv_path}'))
            return

        Product.objects.all().delete()
        self.stdout.write('Cleared existing products...')

        created = 0
        with open(csv_path, newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            batch = []
            for row in reader:
                tags_raw = row.get('tags', '')
                tags = [t.strip() for t in tags_raw.split(',') if t.strip()]
                batch.append(Product(
                    id=int(row['id']),
                    product_name=row['product_name'],
                    product_description=row['product_description'],
                    category=row['category'],
                    tags=tags,
                ))
                if len(batch) >= 100:
                    Product.objects.bulk_create(batch)
                    created += len(batch)
                    batch = []
            if batch:
                Product.objects.bulk_create(batch)
                created += len(batch)

        self.stdout.write(self.style.SUCCESS(
            f'Successfully loaded {created} products.'
        ))
