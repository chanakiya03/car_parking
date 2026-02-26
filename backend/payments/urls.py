from django.urls import path
from . import views

urlpatterns = [
    path('create/', views.create_order, name='create-order'),
    path('qr/create/', views.create_qr_payment, name='create-qr'),
    path('qr/verify/', views.verify_qr_payment, name='verify-qr'),
    path('verify/', views.verify_payment, name='verify-payment'),
    path('status/<int:vehicle_id>/', views.payment_status, name='payment-status'),
]
