from django.core.management.base import BaseCommand
from products.models import Product
import random
import string

class Command(BaseCommand):
    help = 'Generate barcodes for products that don\'t have one'

    def handle(self, *args, **options):
        products_without_barcode = Product.objects.filter(barcode__isnull=True)

        if not products_without_barcode.exists():
            self.stdout.write(self.style.SUCCESS('All products already have barcodes!'))
            return

        generated_barcodes = set()
        for product in products_without_barcode:
            # Generate a unique 12-digit barcode
            barcode = self.generate_unique_barcode(generated_barcodes)
            product.barcode = barcode
            product.save()
            generated_barcodes.add(barcode)
            self.stdout.write(f'Generated barcode {barcode} for product: {product.name}')

        self.stdout.write(self.style.SUCCESS(f'Successfully generated barcodes for {products_without_barcode.count()} products'))

    def generate_unique_barcode(self, existing_barcodes):
        """Generate a unique 12-digit barcode"""
        while True:
            # Generate 12 random digits
            barcode = ''.join(random.choices(string.digits, k=12))

            # Check if this barcode is already used in database or in our current generation
            if not Product.objects.filter(barcode=barcode).exists() and barcode not in existing_barcodes:
                return barcode
