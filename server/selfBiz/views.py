from django.shortcuts import render
from rest_framework.decorators import api_view,permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.views.decorators.csrf import csrf_exempt 
from rest_framework.response import Response
from rest_framework import status

from .models import Business, Expenses, Product, RepairJob
from .serializers import BusinessSerializer, ExpensesSerializer, LiquidityPoolSerializer, ProductSerializer, PurchaseStockSerializer, RegisterSerializer, RepairJobSerializer, SellProductSerializer, UserSerializer
from .services import complete_repair, dashboard_summary, purchase_stock, record_expense,sell_product

# Create your views here.
#register business
@api_view(['POST'])
@permission_classes([AllowAny])
def register(request):
    serializer=RegisterSerializer(data=request.data)

    if serializer.is_valid():
        user=serializer.save()

        return Response({
            "sucess":True,
            "message":"Business Registered Successfully",
            "user":UserSerializer(user).data
        },
         status=status.HTTP_201_CREATED,
         
        )
    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST

    )
#view user profile
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_profile(request):
    serializer=UserSerializer(request.user)
    return Response(serializer.data)

@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def update_profile(request):
    serializer=UserSerializer(
        request.user,
        data=request.data,
        partial=True
        )
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data)
        
    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST,
    )
#==========================#
# UPDATE PASSWORD           #
#==========================#

#view business profile
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_business(request):
    business=request.user.business
    serializer=BusinessSerializer(business)

    return Response(serializer.data)

#update business
@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def update_business(request):
    business=request.user.business
    serializer=BusinessSerializer(
        business,
        data=request.data,
        partial=True
        )
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data)
    
    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST,
    )

#get liquidity pool
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_liquidity_pool(request):
    business=Business.objects.get(user=request.user)
    pool=business.liquidity_pool
    serializer=LiquidityPoolSerializer(pool)
    return Response(serializer.data)

#dashboardsammury
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def dashboard(request):
    business=request.user.business
    
    data=dashboard_summary(business)

    return Response(data)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_product(request):
    serializer=ProductSerializer(data=request.data)

    if serializer.is_valid():
        serializer.save(business=request.user.business)
        return Response(serializer.data,status=status.HTTP_201_CREATED)
    return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def list_products(request):
    products=Product.objects.filter(
        business=request.user.business
        )
    serializer=ProductSerializer(products,many=True)
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_product(request,pk):
    try:
        product=Product.objects.get(
            id=pk,
            business=Business.objects.get(user=request.user)
        )
        
    except Product.DoesNotExist:
        return Response(
            {"error":"Product not found"},
            status=status.HTTP_404_NOT_FOUND
        )
    serializer=ProductSerializer(product)
    return Response({
        "success":  True,
        "message":"Product successfully found",
        "product":ProductSerializer(product).data
    })


#update_product
@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def update_product(request,pk):
    try:
        product=Product.objects.get(
            id=pk,
            business=request.user.business
        )
    except Product.DoesNotExist:
                return Response(
            {"error": "Product not found."},
            status=status.HTTP_404_NOT_FOUND
        )
    serializer=ProductSerializer(
        product,
        data=request.data,
        partial=True
    )
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data)
    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST
        )

#delete product
@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def delete_product(request,pk):
    try:
        product=Product.objects.get(
            id=pk,
            business=request.user.business
        )
    except Product.DoesNotExist:
        return Response("Product not found")
    
    product.delete()
    return Response({"error":"Product deleted successfully"})

#purchase stock
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def add_stock(request):
    serializer=PurchaseStockSerializer(data=request.data)
    
    if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST
            )
    try:
        product=Product.objects.get(
            id=serializer.validated_data["product_id"],
            business=request.user.business
        )

    except Product.DoesNotExist:
        return Response(
            {"error":"Product not found"},
            status=status.HTTP_404_NOT_FOUND
        )
    try:
        total_cost,transaction=purchase_stock(
            product,
            serializer.validated_data['quantity']
        )
        return Response(
            {
                "message": "Stock added successfully.",
                "product_id": product.id,
                "product_name": product.name,
                "transaction_type":transaction.transaction_type,
                "total_cost":total_cost,
                "products":product.refresh_from_db(),
                "new_stock": product.stock_quantity,
            }
        )
    except Exception as e:
        return Response(
            {"error": str(e)},
            status=status.HTTP_400_BAD_REQUEST
        )
#sell product
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def make_sale(request):
    serializer=SellProductSerializer(data=request.data)

    if not serializer.is_valid():
            return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )
    try:
        product=Product.objects.get(
         id=serializer.validated_data["product_id"],
         business=request.user.business
     )
    except Product.DoesNotExist:
        return Response(
            {"error":"Product not found"},
            status=status.HTTP_404_NOT_FOUND
        )
    try:
     profit,transaction=sell_product(
            product,
            quantity=serializer.validated_data["quantity"],
            selling_price=serializer.validated_data["selling_price"]
        )
     
     return Response(
         {
             "message":"Product sale Successful",
                "product_id": product.id,
                "product_name": product.name,
                "products":product.refresh_from_db(),
                "new_stock": product.stock_quantity,
                "transaction_type":transaction.transaction_type,
                "profit":profit
          }
     )
    except Exception as e:
        return Response(
            {"error": str(e)},
            status=status.HTTP_400_BAD_REQUEST
        )
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_repair(request):
    serializer=RepairJobSerializer(data=request.data)
    if serializer.is_valid():
        repair=serializer.save(business=request.user.business)

        return Response({
            "message":"Repair Created (pending completion)",
            "repair":RepairJobSerializer(repair).data,
            "is_completed":repair.is_completed
            
        },
        status=status.HTTP_201_CREATED
        )
    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST
    )

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def list_repair(request):
    repairs=RepairJob.objects.filter(
        business=request.user.business
    ).order_by("created_at")

    serializer=RepairJobSerializer(
        repairs,
        many=True
    )
    return Response({
        "message":"All repaires fetched",
        "total repairs":len(repairs),
        "repairs":serializer.data
        
    })
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def get_repair_job(request, pk):
    try:
        repair = RepairJob.objects.get(
            id=pk,
            business=request.user.business
        )
    except RepairJob.DoesNotExist:
        return Response(
            {"error": "Repair job not found"},
            status=status.HTTP_404_NOT_FOUND,
        )

    serializer = RepairJobSerializer(repair)
    return Response(serializer.data)

@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def update_repair_jobs(request,pk):
    try:
        repair=RepairJob.objects.get(
            id=pk,
            business=request.user.business
        )
    except RepairJob.DoesNotExist:
         return Response(
            {"error": "Repair job not found"},
            status=status.HTTP_404_NOT_FOUND

        )
    serializer=RepairJobSerializer(
        repair,
        data=request.data,
        partial=True

    )
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data)
    
    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST
    )
 
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def complete_repair_view(request,pk):
    try:
        repair=RepairJob.objects.get(
            id=pk,
            business=request.user.business
        )
    except RepairJob.DoesNotExist:
        return Response(
            {"error":"Repair not found"},
           status=status.HTTP_404_NOT_FOUND
        )
    try:
        profit,transaction=complete_repair(repair)
        repair.refresh_from_db()

        return Response(
            {
            "message":"Repair Completed Successfull",
             "repair_id": repair.id,
            "customer": repair.customer_name,
            "device": repair.device,
            "profit": profit,
            "is_completed": repair.is_completed,
            "transaction_type":transaction.transaction_type
            }
        )
    except ValueError as e:
        return Response(
            {"error":str(e)},
             status=status.HTTP_400_BAD_REQUEST
        )
    
@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def delete_repair(request,pk):
    try:
        repair=RepairJob.objects.get(
            id=pk,
            business=request.user.business
        )
    except RepairJob.DoesNotExist:
        return Response(
            {"error":"Repair not found!!!"},
            status=status.HTTP_404_NOT_FOUND
        )
    repair.delete()
    return Response({
        "message": "Repair job deleted successfully."
    })
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def add_expense(request):
    serializer=ExpensesSerializer(data=request.data)

    if not serializer.is_valid():
        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )
    try:
        expense,transaction=record_expense(
            business=request.user.business,
            title=serializer.validated_data['title'],
            category=serializer.validated_data['category'],
            amount=serializer.validated_data["amount"],
            notes=serializer.validated_data.get("notes", "")
        )

        return Response({
            "message":"Expense Recorded Successful",
            "expense":ExpensesSerializer(expense).data,
            "transaction":{
                "id":transaction.id,
                "transaction_type":transaction.transaction_type,
                "amount":transaction.amount
            }
        },
        status=status.HTTP_201_CREATED
        )
    except Exception as e:
        return Response(
            {"error":str(e)},
            status=status.HTTP_400_BAD_REQUEST
        )
    
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def list_expenses(request):
    expenses=Expenses.objects.filter(
        business=request.user.business
    )

    serializer=ExpensesSerializer(expenses, many=True)

    return Response(
        {
            "message":"Expenses fetched successful.",
            "total_expenses":len(expenses),
            "expenses":serializer.data,
            },
            status=status.HTTP_400_BAD_REQUEST

    )
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_expense(request,pk):
    try:
        expense=Expenses.objects.get(
            id=pk,
            business=request.user.business
        )
    except Expenses.DoesNotExist:
        return Response({
            "error":"Expense not found"
        },status=status.HTTP_404_NOT_FOUND)

    return Response({
        "message":"Expense found successfully",
        "expense":ExpensesSerializer(expense).data
    })

@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def delete_expense(request, pk):
    try:
        expense=Expenses.objects.get(
            id=pk,
            business=request.user.business
        )
    except Expenses.DoesNotExist:
        return Response({
            "error":"Expense not found"
        },status=status.HTTP_404_NOT_FOUND
        )
    expense.delete()
    return Response({
        "message":"Expense Deleted Successful"
    })


    









        


    
    




    
 
    

    
    
    
