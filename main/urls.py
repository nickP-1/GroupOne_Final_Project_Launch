from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('inventory/', views.inventory, name='inventory'),
    path('card/<int:card_id>/', views.card_detail, name='card_detail'),
    path('order/<int:order_id>/', views.order_confirmation, name='order_confirmation'),
    path('cart/checkout/', views.checkout, name='checkout'),
    path('cart/', views.cart, name='cart'),
    path('cart/add/<int:card_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/update/<int:item_id>/', views.update_cart_item, name='update_cart_item'),
    path('cart/remove/<int:item_id>/', views.remove_cart_item, name='remove_cart_item'),
    path('orders/', views.order_history, name='order_history'),
]