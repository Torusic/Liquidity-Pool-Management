from decimal import Decimal
from django.db import transaction
from.models import Business, LiquidityPool, Transaction,Expenses,OwnerWithdrawal

LIQUIDITY_PERCENT=Decimal('0.30')
OPERATIONS_PERCENT=Decimal('0.30')
GROWTH_PERCENT=Decimal('0.15')
OWNER_PERCENT=Decimal('0.15')
EMERGENCY_PERCENT=Decimal('0.10')


#get business liquidity pool
def get_pool(business):
    return business.liquidity_pool

#all money first enter liqidity pool
@transaction.atomic
def recieve_income(business,transaction_type, amount,description=""):
    amount=Decimal(str(amount))

    pool=business.liquidity_pool
    if amount <= 0:
       raise ValueError("Amount must be greater than zero.")

    transaction=Transaction.objects.create(
        business=business,
        transaction_type=transaction_type,
        amount=amount,
        description=description
    )

    pool.total_balance+=amount
    pool.liquidity_floor += amount * LIQUIDITY_PERCENT
    pool.operations_balance += amount * OPERATIONS_PERCENT
    pool.growth_balance += amount * GROWTH_PERCENT
    pool.owner_balance += amount * OWNER_PERCENT
    pool.emergency_balance += amount * EMERGENCY_PERCENT
    pool.save()

    return pool,transaction

#check whether business can spend
def can_spend(business,amount):
    amount=Decimal(str(amount))
    pool=get_pool(business)
    if amount <= 0:
       raise ValueError("Amount must be greater than zero.")

    remaining=pool.total_balance-amount

    return remaining>=pool.liquidity_floor

#purchase stock
@transaction.atomic
def purchase_stock(product,quantity):
    quantity=int(quantity)
    business=product.business
    pool=get_pool(business)

    total_cost=product.buying_price*quantity

    if not can_spend(business,total_cost):
        raise ValueError("Liquidity Protection Triggered !!!")
    if total_cost > pool.operations_balance:
        raise ValueError("Insufficient operational funds.")
    product.stock_quantity+=quantity
    product.save()
    
    transaction=Transaction.objects.create(
        business=business,
        transaction_type='stock_purchase',
        amount=total_cost,
        description=f"Purchased {quantity} x {product.name}"
    )

    pool.total_balance-=total_cost
    pool.operations_balance -= total_cost 
    pool.save()

    return total_cost,transaction

#sell product
@transaction.atomic
def sell_product(product,quantity,selling_price):
    quantity=int(quantity)
    selling_price = Decimal(str(selling_price))
    
    if quantity>product.stock_quantity:
        raise ValueError("Not enough stock")
    
    revenue=selling_price*quantity
    cost=product.buying_price*quantity
    profit=revenue-cost
    
    product.stock_quantity-=quantity
    product.save()

    pool,transaction=recieve_income(
        business=product.business,
        transaction_type="sale",
        amount=revenue,
        description=f"Sale of {product.name}"
    )

    
    pool.accumulated_profit+=profit
    pool.save()

    return profit,transaction

#complete repair job
@transaction.atomic
def complete_repair(job):
    if job.is_completed:
        raise ValueError("Repair completed")
    
    revenue=job.amount_paid
    cost=job.labor_cost+job.parts_cost
    profit=revenue-cost

    pool,transaction=recieve_income(
        business=job.business,
        transaction_type="repair",
        amount=revenue,
        description=f"Repair service - {job.device}"
    )
    

    
    pool.accumulated_profit+=profit
    pool.save()

    job.is_completed=True
    job.save()

    return profit,transaction

#Record expense
@transaction.atomic
def record_expense(business, title,category, amount, notes=""):
    amount=Decimal(str(amount))
    pool=get_pool(business)
    if not can_spend(business, amount):
        raise ValueError("Liquidity floor protection triggered !!!")
    if amount <= 0:
       raise ValueError("Amount must be greater than zero.")
    if amount > pool.operations_balance:
      raise ValueError("Insufficient operational funds.")
    
    expense=Expenses.objects.create(
        business=business,
        title=title,
        category=category,
        amount=amount,
        notes=notes
    )
    transaction=Transaction.objects.create(
        business=business,
        transaction_type="expense",
        amount=amount,
        description=f"{title}-({category})"
    )

    
    pool.total_balance-=amount
    pool.operations_balance -= amount
    pool.accumulated_profit -= amount
    

    pool.save()
    return expense,transaction

#owner withdrawal
@transaction.atomic
def withdraw_owner_money(business, amount):
    amount=Decimal(str(amount))
    pool=get_pool(business)
    if amount <= 0:
       raise ValueError("Amount must be greater than zero.")

    if amount>pool.owner_balance:
        raise ValueError("Amount excceds Owner's available balance")
    if not can_spend(business, amount):
       raise ValueError("Withdrawal would violate the liquidity floor.")
    
    
    pool.total_balance-=amount
    pool.owner_balance -= amount

    pool.save()

    OwnerWithdrawal.objects.create(
        business=business,
        amount=amount
    )

    return amount

#dashboard summary
def dashboard_summary(business):
    pool=get_pool(business)

    return{
        "total_balance": pool.total_balance,
        "liquidity_floor": pool.liquidity_floor,
        "operations_balance": pool.operations_balance,
        "growth_balance": pool.growth_balance,
        "owner_balance": pool.owner_balance,
        "emergency_balance": pool.emergency_balance,
        "accumulated_profit": pool.accumulated_profit,
    }


















