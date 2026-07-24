from decimal import Decimal
from django.db import transaction
from.models import LiquidityPool, Transaction,Expenses,OwnerWithdrawal

LIQUIDITY_PERCENT=Decimal('0.30')
OPERATIONS_PERCENT=Decimal('0.30')
GROWTH_PERCENT=Decimal('0.15')
OWNER_PERCENT=Decimal('0.15')
EMERGENCY_PERCENT=Decimal('0.10')

#get business liquidity pool
def get_pool(business):
    return LiquidityPool.objects.get(business=business)

#all money first enter liqidity pool
@transaction.atomic
def recieve_income(business, amount,description=""):
    amount=Decimal(str(amount))

    pool=business.liquidity_pool

    Transaction.objects.create(
        business=business,
        amount=amount,
        description=description
    )

    pool.total_balance+=amount
    pool.liquidity_floor+=amount*LIQUIDITY_PERCENT
    pool.operations_balance+=amount*OPERATIONS_PERCENT
    pool.growth_balance+=amount*GROWTH_PERCENT
    pool.owner_balance+=amount*OPERATIONS_PERCENT
    pool.emergency_balance+=amount*EMERGENCY_PERCENT
    pool.save()

    return pool

#check whether business can spend
def can_spend(business,amount):
    amount=Decimal(str(amount))
    pool=get_pool(business)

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
        return ValueError("Liquidity Protection Triggered !!!")
    product.stock_quantity+=quantity
    product.save()

    pool.total_balance-=total_cost
    pool.operations_balance-=total_cost
    pool.save()

    return total_cost

#sell product
@transaction.atomic
def sell_product(product,quantity):
    quantity=int(quantity)
    
    if quantity<product.stock_quantity:
        return ValueError("Not enough stock")
    
    revenue=product.selling_price*quantity
    cost=product.buying_price*quantity
    profit=revenue-cost
    
    product.stock_quantity-=quantity
    product.save()

    recieve_income(
        business=product.business,
        amount=revenue,
        description=f"Sale of {product.name}"
    )

    pool=get_pool(product.business)
    pool.accumulated_profit+=profit
    pool.save()

    return profit

#complete repair job
@transaction.atomic
def complete_repair(job):
    if job.is_completed:
        raise ValueError("Repair completed")
    
    revenue=job.amount_paid
    cost=job.labor_cost+job.parts_cost
    profit=revenue-cost

    recieve_income(
        business=job.business,
        amount=revenue,
        description=f"Repair service - {job.device}"
    )

    pool=get_pool(job.business)
    pool.accumulated_profit+=profit
    pool.save()

    job.is_completed=True
    job.save()

    return profit

#Record expense
@transaction.atomic
def record_expense(business, title, amount, notes=""):
    amount=Decimal(str(amount))
    
    if not can_spend(business, amount):
        return ValueError("Liquidity floor protection triggered !!!")
    
    expense=Expenses.objects.create(
        business=business,
        title=title,
        amount=amount,
        notes=notes
    )

    pool=get_pool(business)
    pool.total_balance-=amount
    pool.operational_balance-=amount
    pool.accumulated_profit-=amount

    pool.save()
    return expense

#owner withdrawal
@transaction.atomic
def withraw_owner_money(business, amount):
    amount=Decimal(str(amount))
    pool=get_pool(business)

    if amount>pool.owner_balance:
        return ValueError("Amount excceds Owner's available balance")
    
    pool.owner_balance-=amount
    pool.total_balance-=amount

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


















