from django.db import models
from django.contrib.auth.models import AbstractUser
from decimal import Decimal

# Create your models here.

class User(AbstractUser):
    #Business owner account used for login
    phone_number=models.CharField(max_length=20, blank=True, null=True)

    def __str__(self):
        return self.username


class Business(models.Model):
    user=models.OneToOneField(User, on_delete=models.CASCADE, related_name='business')
    name=models.CharField(max_length=255)
    owner_name=models.CharField(max_length=255)
    email=models.EmailField(blank=True)
    phone=models.CharField(max_length=30, blank=True)
    address=models.TextField(blank=True)
    created_at=models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class LiquidityPool(models.Model):
    business=models.OneToOneField(Business, on_delete=models.CASCADE, related_name='liquidity_pool')
    total_balance=models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    liquidity_floor=models.DecimalField(max_digits=12,decimal_places=2,default=Decimal("0.00"))
    operations_balance=models.DecimalField(max_digits=12,decimal_places=2,default=Decimal("0.00"))
    growth_balance=models.DecimalField(max_digits=12,decimal_places=2,default=Decimal("0.00"))
    owner_balance=models.DecimalField(max_digits=12,decimal_places=2,default=Decimal("0.00"))
    emergency_balance=models.DecimalField(max_digits=12,decimal_places=2,default=Decimal("0.00"))
    accumulated_profit=models.DecimalField(max_digits=12,decimal_places=2,default=Decimal("0.00"))

    updated_at=models.DateTimeField(auto_now=True)
    def __str__(self):
        return f"{self.business.name}'s liquidity pool"

class Transaction(models.Model):
    business=models.ForeignKey(Business, on_delete=models.CASCADE,related_name='transactions')
    TRANSACTION_TYPES = [
    ("capital", "Capital Injection"),
    ("sale", "Product Sale"),
    ("repair", "Repair Income"),
    ("stock_purchase", "Stock Purchase"),
    ("expense", "Business Expense"),
    ("owner_withdrawal", "Owner Withdrawal"),
    ("refund", "Customer Refund"),
    ("adjustment", "Manual Adjustment"),
]
    amount=models.DecimalField(max_digits=14,decimal_places=2)
    transaction_type = models.CharField(max_length=30,choices=TRANSACTION_TYPES)
    description=models.TextField(blank=True, null=True, max_length=255)
    created_at=models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.business.name} - {self.amount}"

class Product(models.Model):
    business=models.ForeignKey(Business, on_delete=models.CASCADE, related_name='products')
    name=models.CharField(max_length=255)
    buying_price=models.DecimalField(max_digits=12,decimal_places=2)
    selling_price=models.DecimalField(max_digits=12,decimal_places=2)
    stock_quantity=models.PositiveIntegerField(default=0)
    created_at=models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class RepairJob(models.Model):
    business=models.ForeignKey(Business, on_delete=models.CASCADE,related_name="repair_jobs")
    customer_name=models.CharField(max_length=255)
    device=models.CharField(max_length=255)
    problem=models.TextField()
    labor_cost = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    parts_cost = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    amount_paid = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)
    is_completed = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.customer_name} - {self.device}"
    
class Expenses(models.Model):
    EXPENSE_CATEGORIES = [
        ("rent", "Rent"),
        ("utilities", "Utilities"),
        ("salary", "Salary/Wages"),
        ("transport", "Transport"),
        ("stock", "Stock Purchase"),
        ("equipment", "Equipment & Tools"),
        ("maintenance", "Maintenance"),
        ("marketing", "Marketing & Advertising"),
        ("internet", "Internet & Communication"),
        ("tax", "Taxes & Licenses"),
        ("office", "Office Supplies"),
        ("misc", "Miscellaneous"),
    ]
    business=models.ForeignKey(Business, on_delete=models.CASCADE, related_name='expenses')
    category = models.CharField(max_length=30,choices=EXPENSE_CATEGORIES,default="misc")
    title=models.CharField(max_length=255)
    amount = models.DecimalField(max_digits=14, decimal_places=2)
    notes=models.TextField(blank=True)
    created_at=models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
    
class OwnerWithdrawal(models.Model):
    business=models.ForeignKey(Business, on_delete=models.CASCADE, related_name='owner_withdrawal')
    amount=models.DecimalField(max_digits=14, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return f"{self.business.name} - {self.amount}"