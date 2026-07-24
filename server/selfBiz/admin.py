from django.contrib import admin
from .models import Business, Expenses, LiquidityPool, OwnerWithdrawal,Transaction,Product,RepairJob, User

# Register your models here.
admin.site.register(User)
admin.site.register(Business)
admin.site.register(LiquidityPool)
admin.site.register(Product)
admin.site.register(Transaction)
admin.site.register(RepairJob)
admin.site.register(Expenses)
admin.site.register(OwnerWithdrawal)
