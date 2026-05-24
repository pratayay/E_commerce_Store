import random
from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from faker import Faker
from store.models import Collection, Product, Promotion, Customer, Address, Order, OrderItem, Cart, CartItem

class Command(BaseCommand):
    help = 'Seeds the database with realistic mock data'

    def handle(self, *args, **options):
        fake = Faker()
        
        self.stdout.write('Deleting old data...')
        CartItem.objects.all().delete()
        Cart.objects.all().delete()
        OrderItem.objects.all().delete()
        Order.objects.all().delete()
        Address.objects.all().delete()
        Customer.objects.all().delete()
        Product.objects.all().delete()
        Collection.objects.all().delete()
        Promotion.objects.all().delete()

        self.stdout.write('Creating Promotions...')
        promotions = []
        for _ in range(5):
            promo = Promotion.objects.create(
                description=fake.catch_phrase(),
                discount=round(random.uniform(5.0, 50.0), 2),
                start_date=timezone.now().date(),
                end_date=timezone.now().date() + timedelta(days=random.randint(5, 30))
            )
            promotions.append(promo)

        self.stdout.write('Creating Collections...')
        collections = []
        categories = ['Electronics', 'Clothing', 'Home & Garden', 'Sports', 'Books', 'Toys', 'Health & Beauty', 'Automotive']
        for cat in categories:
            col = Collection.objects.create(title=cat)
            collections.append(col)

        self.stdout.write('Creating Products (1000)...')
        products = []
        for i in range(1000):
            product = Product.objects.create(
                slug=f"{fake.slug()}-{i}", # Ensure unique slug for large count
                title=fake.catch_phrase()[:255],
                description=fake.text(max_nb_chars=200),
                unit_price=round(random.uniform(10.0, 1000.0), 2),
                inventory=random.randint(0, 100),
                collection=random.choice(collections)
            )
            # Add random promotions
            if random.choice([True, False]):
                product.promotions.add(random.choice(promotions))
            products.append(product)
            if i % 100 == 0:
                self.stdout.write(f"  Created {i} products...")

        # Set featured products for collections
        for col in collections:
            col_products = Product.objects.filter(collection=col)
            if col_products.exists():
                col.featured_product = random.choice(col_products)
                col.save()

        self.stdout.write('Creating Customers and Addresses...')
        customers = []
        memberships = ['B', 'S', 'G']
        for _ in range(100): # Increased customers to support more orders
            customer = Customer.objects.create(
                first_name=fake.first_name(),
                last_name=fake.last_name(),
                email=fake.unique.email(),
                phone=fake.phone_number()[:20],
                birth_date=fake.date_of_birth(minimum_age=18, maximum_age=80),
                membership=random.choice(memberships)
            )
            customers.append(customer)
            
            Address.objects.create(
                customer=customer,
                street=fake.street_address(),
                city=fake.city(),
                state=fake.state(),
                country=fake.country()[:255],
                zip_code=fake.postcode()
            )

        self.stdout.write('Creating Orders and Order Items (1000)...')
        statuses = ['P', 'C', 'F']
        for i in range(1000):
            customer = random.choice(customers)
            order = Order.objects.create(
                customer=customer,
                payment_status=random.choice(statuses)
            )
            
            # Add 1 to 5 items to each order
            for _ in range(random.randint(1, 5)):
                product = random.choice(products)
                OrderItem.objects.create(
                    order=order,
                    product=product,
                    quantity=random.randint(1, 4),
                    unit_price=product.unit_price
                )
            if i % 100 == 0:
                self.stdout.write(f"  Created {i} orders...")

        # Ensure we have an admin user
        from django.contrib.auth.models import User
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@example.com', 'admin')
            self.stdout.write("Created superuser 'admin' with password 'admin'")

        self.stdout.write(self.style.SUCCESS('Successfully seeded the database!'))
