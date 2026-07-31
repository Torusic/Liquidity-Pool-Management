from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Business, Expenses, LiquidityPool, OwnerWithdrawal, Product, RepairJob, Transaction

User=get_user_model()

#user registration
class RegisterSerializer(serializers.ModelSerializer):
    password=serializers.CharField(write_only=True,required=True,style={'input_type': 'password'})
    business_name=serializers.CharField(write_only=True)
    owner_name=serializers.CharField(write_only=True)
    
    class Meta:
        model=User
        fields=[
            "username",
            "email",
            "phone_number",
            "password",
            "business_name",
            "owner_name"
        ]
    def create(self, validated_data):
        business_name=validated_data.pop("business_name")
        owner_name=validated_data.pop("owner_name")
        password=validated_data.pop("password")

        user=User(**validated_data)
        user.set_password(password)
        user.save()

        business=Business.objects.create(
            user=user,
            name=business_name,
            owner_name=owner_name,
            email=user.email,
            phone=user.phone_number or ""
        )

        LiquidityPool.objects.create(
            business=business
        )

        return user
    
class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model=User
        fields=[
            "id",
            "username",
            "email",
            "phone_number",
        ]

class BusinessSerializer(serializers.ModelSerializer):

    class Meta:
        model = Business
        fields = "__all__"

class LiquidityPoolSerializer(serializers.ModelSerializer):

    class Meta:
        model = LiquidityPool
        fields = "__all__"

class TransactionSerializer(serializers.ModelSerializer):

    class Meta:
        model = Transaction
        fields = "__all__"

class ProductSerializer(serializers.ModelSerializer):

    class Meta:
        model = Product
        fields = "__all__"
        read_only_fields = ['id', 'created_at', 'business']

class RepairJobSerializer(serializers.ModelSerializer):

    class Meta:
        model = RepairJob
        fields = "__all__"
        read_only_fields=['id','business']

class ExpensesSerializer(serializers.ModelSerializer):

    class Meta:
        model = Expenses
        fields = "__all__"
        read_only_fields=['business']

class OwnerWithdrawalSerializer(serializers.ModelSerializer):

    class Meta:
        model = OwnerWithdrawal
        fields = "__all__"

class RecieveIncomeSerializer(serializers.ModelSerializer):
    amount=serializers.DecimalField(max_digits=14,decimal_places=2)
    description=serializers.CharField(required=False, allow_blank=True)

class PurchaseStockSerializer(serializers.Serializer):
    product_id=serializers.IntegerField()
    quantity=serializers.IntegerField(min_value=1)

class SellProductSerializer(serializers.Serializer):
    product_id = serializers.IntegerField()
    quantity = serializers.IntegerField(min_value=1)
    selling_price = serializers.DecimalField(max_digits=12, decimal_places=2)

class OwnerWithdrawSerializer(serializers.Serializer):
    amount = serializers.DecimalField(max_digits=14, decimal_places=2)

class ExpenseCreateSerializer(serializers.Serializer):
    title = serializers.CharField(max_length=255)
    amount = serializers.DecimalField(max_digits=14,decimal_places=2)
    notes = serializers.CharField( required=False,allow_blank=True )

class DashboardSerializer(serializers.Serializer):
    total_balance = serializers.DecimalField(max_digits=14,decimal_places=2 )
    liquidity_floor = serializers.DecimalField(max_digits=14, decimal_places=2)
    operations_balance = serializers.DecimalField(max_digits=14,decimal_places=2 )
    growth_balance = serializers.DecimalField( max_digits=14, decimal_places=2)
    owner_balance = serializers.DecimalField( max_digits=14, decimal_places=2)
    emergency_balance = serializers.DecimalField( max_digits=14,    decimal_places=2 )
    accumulated_profit = serializers.DecimalField( max_digits=14,  decimal_places=2 )



