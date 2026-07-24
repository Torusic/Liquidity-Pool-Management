from django.shortcuts import render
from rest_framework.decorators import api_view,permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

from .models import Business, Product
from .serializers import BusinessSerializer, LiquidityPoolSerializer, ProductSerializer, RegisterSerializer, UserSerializer
from .services import dashboard_summary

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
        patial=True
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
        return(serializer.data)
    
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
        "product":serializer.data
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




    
 
    

    
    
    
