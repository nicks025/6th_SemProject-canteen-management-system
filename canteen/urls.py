from django.urls import path
from . import views

app_name = 'canteen'

urlpatterns = [
    path('dashboard/', views.dashboard, name='dashboard'),
    path('food/', views.manage_food, name='manage_food'),
    path('food/add/', views.add_food, name='add_food'),
    path('food/edit/<int:food_id>/', views.edit_food, name='edit_food'),
    path('orders/', views.manage_orders, name='manage_orders'),
    path('orders/update/<int:order_id>/', views.update_order_status, name='update_order_status'),
]
