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
    path('product/<int:pk>/update/',views.update_product,name='update'),
    path('product/<int:pk>/delete/',views.delete_product,name='delete'),
    path('product/add_stock/',views.add_stock,name='add_stock'),
    path('product/sale/',views.make_sale,name='make_sale'),
    path('repair/create/',views.create_repair,name='create_repair'),
    path('repair/list_repair/',views.list_repair,name='list_repair'),
    path('repair/<str:identifier>/get_repair/',views.get_repair_job,name='get_repair'),
    path('repair/<int:pk>/update_repair/',views.update_repair_jobs,name='update_repair'),
    path('repair/<int:pk>/complete_repair/',views.complete_repair_view,name='complete_repair'),
    path('repair/<int:pk>/delete_repair/',views.delete_repair,name='delete repair'),
    path('expense/add_expense/',views.add_expense,name='add_expense'),
    path('expense/list_expenses/',views.list_expenses,name='list_expense'),
    path('expense/<int:pk>/get_expense/',views.get_expense,name='get_expense'),
    path('expense/<int:pk>/delete_expense/',views.delete_expense,name='delete_expense'),


    



]