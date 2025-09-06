from django.core.management.base import BaseCommand
from products.models import Category, Product, Transaction, Sale
from decimal import Decimal
from django.utils import timezone
import random

class Command(BaseCommand):
    help = 'Populate the database with sample data for demo purposes'

    def handle(self, *args, **options):
        self.stdout.write('Creating sample data...')

        # Create categories
        categories_data = [
            {'name': 'Electronics', 'description': 'Electronic devices and accessories'},
            {'name': 'Clothing', 'description': 'Apparel and fashion items'},
            {'name': 'Books', 'description': 'Books and educational materials'},
            {'name': 'Home & Garden', 'description': 'Home improvement and gardening supplies'},
            {'name': 'Sports', 'description': 'Sports equipment and accessories'},
        ]

        categories = []
        for cat_data in categories_data:
            category, created = Category.objects.get_or_create(
                name=cat_data['name'],
                defaults={'description': cat_data['description']}
            )
            categories.append(category)
            if created:
                self.stdout.write(f'Created category: {category.name}')

        # Create products
        products_data = [
            {'name': 'Wireless Headphones', 'category': categories[0], 'cost_price': Decimal('45.00'), 'selling_price': Decimal('89.99'), 'stock_quantity': 25, 'min_stock_level': 5},
            {'name': 'Smart Watch', 'category': categories[0], 'cost_price': Decimal('120.00'), 'selling_price': Decimal('249.99'), 'stock_quantity': 12, 'min_stock_level': 3},
            {'name': 'Laptop Stand', 'category': categories[0], 'cost_price': Decimal('15.00'), 'selling_price': Decimal('34.99'), 'stock_quantity': 8, 'min_stock_level': 5},
            {'name': 'Cotton T-Shirt', 'category': categories[1], 'cost_price': Decimal('8.00'), 'selling_price': Decimal('19.99'), 'stock_quantity': 45, 'min_stock_level': 10},
            {'name': 'Denim Jeans', 'category': categories[1], 'cost_price': Decimal('25.00'), 'selling_price': Decimal('59.99'), 'stock_quantity': 18, 'min_stock_level': 8},
            {'name': 'Python Programming Book', 'category': categories[2], 'cost_price': Decimal('20.00'), 'selling_price': Decimal('49.99'), 'stock_quantity': 30, 'min_stock_level': 5},
            {'name': 'Garden Hose', 'category': categories[3], 'cost_price': Decimal('12.00'), 'selling_price': Decimal('29.99'), 'stock_quantity': 15, 'min_stock_level': 5},
            {'name': 'Yoga Mat', 'category': categories[4], 'cost_price': Decimal('18.00'), 'selling_price': Decimal('39.99'), 'stock_quantity': 22, 'min_stock_level': 6},
            {'name': 'Basketball', 'category': categories[4], 'cost_price': Decimal('15.00'), 'selling_price': Decimal('34.99'), 'stock_quantity': 3, 'min_stock_level': 5},  # Low stock example
            {'name': 'LED Desk Lamp', 'category': categories[0], 'cost_price': Decimal('22.00'), 'selling_price': Decimal('49.99'), 'stock_quantity': 14, 'min_stock_level': 4},
        ]

        products = []
        for prod_data in products_data:
            product, created = Product.objects.get_or_create(
                name=prod_data['name'],
                defaults={
                    'category': prod_data['category'],
                    'cost_price': prod_data['cost_price'],
                    'selling_price': prod_data['selling_price'],
                    'stock_quantity': prod_data['stock_quantity'],
                    'min_stock_level': prod_data['min_stock_level'],
                }
            )
            products.append(product)
            if created:
                self.stdout.write(f'Created product: {product.name}')

        # Create some transactions
        for i in range(20):
            product = random.choice(products)
            transaction_type = random.choice(['IN', 'OUT', 'SALE'])
            quantity = random.randint(1, 10)

            if transaction_type == 'IN':
                product.stock_quantity += quantity
            elif transaction_type in ['OUT', 'SALE']:
                if product.stock_quantity >= quantity:
                    product.stock_quantity -= quantity
                else:
                    continue  # Skip if not enough stock

            product.save()

            Transaction.objects.create(
                product=product,
                transaction_type=transaction_type,
                quantity=quantity,
                price_per_unit=product.selling_price if transaction_type == 'SALE' else product.cost_price,
                notes=f'Sample transaction {i+1}'
            )

        # Create some sales
        for i in range(5):
            sale_products = random.sample(products, random.randint(1, 3))
            total_amount = sum(prod.selling_price * random.randint(1, 3) for prod in sale_products)

            Sale.objects.create(
                total_amount=total_amount,
                tax_amount=total_amount * Decimal('0.08'),  # 8% tax
                discount_amount=Decimal('0.00'),
                payment_method=random.choice(['Cash', 'Card', 'Online']),
            )

        self.stdout.write(self.style.SUCCESS('Sample data created successfully!'))
        self.stdout.write('Admin login: admin / admin123')
