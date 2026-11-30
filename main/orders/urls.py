from django.urls import path
from . import views


app_name = 'orders'

urlpatterns = [
    path('', views.order_list, name='order_list'),
    path('create/', views.order_create, name='order_create'),
    path('<int:order_id>/done/', views.order_done, name='order_done'),
]