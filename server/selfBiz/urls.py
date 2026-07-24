from django.urls import path
from . import views
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)
urlpatterns=[
    path('register/',views.register,name='register'),
    path('login/',TokenObtainPairView.as_view(),name='login'),
    path('business/',views.get_business,name='business'),
    path('profile/',views.user_profile,name='profile'),
    path('pool/',views.get_liquidity_pool,name='liquidity_pool'),
    path("dashboard/", views.dashboard, name='dashboard'),
    path('product/create/',views.create_product,name='create_product'),
    path('product/products_list/',views.list_products,name='list_products'),
    path('product/<int:pk>/',views.get_product,name='get_product'),
    path('product/<int:pk>/update/',views.update_product,name='update')

]