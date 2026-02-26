from rest_framework import serializers
from .models import Payment


class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = '__all__'


class CreateOrderSerializer(serializers.Serializer):
    vehicle_id = serializers.IntegerField()
    amount = serializers.FloatField()


class VerifyPaymentSerializer(serializers.Serializer):
    razorpay_order_id = serializers.CharField()
    razorpay_payment_id = serializers.CharField()
    razorpay_signature = serializers.CharField()
    vehicle_id = serializers.IntegerField()
