from django.db import models
from django.utils import timezone
import uuid

class Promotion(models.Model):
    description=models.CharField(max_length=255)
    discount=models.DecimalField(max_digits=5, decimal_places=2) # Changed to DecimalField
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)

class Collection(models.Model):
    title=models.CharField(max_length=255)
    featured_product=models.ForeignKey('Product',on_delete=models.SET_NULL,null=True,related_name='+')

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = 'Category'
        verbose_name_plural = 'Categories'
        ordering = ['title']

class Product(models.Model):
    slug=models.SlugField()
    title=models.CharField(max_length=255)
    description=models.TextField()
    image=models.ImageField(upload_to='products/', null=True, blank=True)
    unit_price=models.DecimalField(max_digits=8,decimal_places=2) # increased digits
    inventory=models.IntegerField()
    last_update=models.DateTimeField(auto_now=True)
    created_at=models.DateTimeField(default=timezone.now)
    collection=models.ForeignKey(Collection,on_delete=models.PROTECT)
    promotions=models.ManyToManyField(Promotion, blank=True)

    def __str__(self):
        return self.title

class Customer(models.Model):
    MEMBERSHIP_BRONZE='B'
    MEMBERSHIP_SILVER='S'
    MEMBERSHIP_GOLD='G'

    MEMBERSHIP_CHOICES=[
        (MEMBERSHIP_BRONZE,'Bronze'),
        (MEMBERSHIP_SILVER,'Silver'),
        (MEMBERSHIP_GOLD,'Gold')
    ]
    first_name=models.CharField(max_length=255)
    last_name=models.CharField(max_length=255)
    email=models.EmailField(unique=True)
    phone=models.CharField(max_length=20) # increased length
    birth_date=models.DateField(null=True)
    membership=models.CharField(max_length=10,choices=MEMBERSHIP_CHOICES,default=MEMBERSHIP_BRONZE)
    created_at=models.DateTimeField(default=timezone.now)
    updated_at=models.DateTimeField(auto_now=True, null=True)

    class Meta:
        db_table='store_customer'
        indexes=[
            models.Index(fields=['last_name','first_name'])
        ]
        

class Order(models.Model):
    uid = models.UUIDField(default=uuid.uuid4, editable=False, unique=True) # Added order tracking ID
    placed_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)
    STATUS_PENDING='P'
    STATUS_COMPLETE='C'
    STATUS_FAILED='F'
    STATUS_CHICES=[
        (STATUS_COMPLETE,'Complete'),
        (STATUS_PENDING,'Pending'),
        (STATUS_FAILED,'Failed')
    ] 
    payment_status=models.CharField(max_length=1,choices=STATUS_CHICES,default=STATUS_PENDING)
    customer=models.ForeignKey(Customer,on_delete=models.PROTECT)

class OrderItem(models.Model):
    order=models.ForeignKey(Order,on_delete=models.PROTECT)
    product=models.ForeignKey(Product,on_delete=models.PROTECT)
    quantity=models.PositiveSmallIntegerField()
    unit_price=models.DecimalField(max_digits=8,decimal_places=2)

    @property
    def subtotal(self):
        return self.quantity * self.unit_price

class Address(models.Model):
    customer=models.OneToOneField(Customer,on_delete=models.CASCADE,primary_key=True)
    street=models.CharField(max_length=255)
    city=models.CharField(max_length=255)
    state=models.CharField(max_length=255, null=True, blank=True)
    country=models.CharField(max_length=255, default='India')
    zip_code=models.CharField(max_length=255,null=True)

class Cart(models.Model):
    created_at=models.DateTimeField(auto_now_add=True)

class CartItem(models.Model):
    cart=models.ForeignKey(Cart,on_delete=models.CASCADE)
    product=models.ForeignKey(Product,on_delete=models.CASCADE)
    quantity=models.PositiveSmallIntegerField()
    unit_price=models.DecimalField(max_digits=8,decimal_places=2, null=True)

    @property
    def subtotal(self):
        price = self.unit_price or self.product.unit_price
        return self.quantity * price

    class Meta:
        unique_together = [['cart', 'product']]
