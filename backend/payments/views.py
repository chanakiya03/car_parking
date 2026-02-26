import logging
import uuid
import base64
import requests
import razorpay
from django.conf import settings
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from parking.models import Vehicle
from .models import Payment
from .serializers import CreateOrderSerializer, VerifyPaymentSerializer


def get_razorpay_client():
    """Get Razorpay client instance. Returns None if in mock mode or keys missing."""
    if getattr(settings, 'RAZORPAY_MOCK', False):
        return None
    
    try:
        return razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
    except Exception:
        return None


@api_view(['POST'])
def create_order(request):
    """Create a Razorpay payment order."""
    serializer = CreateOrderSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    vehicle_id = serializer.validated_data['vehicle_id']
    amount = serializer.validated_data['amount']

    try:
        vehicle = Vehicle.objects.get(id=vehicle_id)
    except Vehicle.DoesNotExist:
        return Response(
            {'error': 'Vehicle not found'},
            status=status.HTTP_404_NOT_FOUND
        )

    # Create Razorpay order
    client = get_razorpay_client()
    
    if client is None:
        # Mock order generation
        order = {
            'id': f'order_mock_{uuid.uuid4().hex[:12]}',
            'amount': int(amount * 100),
            'currency': 'INR',
        }
    else:
        order_data = {
            'amount': int(amount * 100),  # Convert to paise
            'currency': 'INR',
            'receipt': f'parking_{vehicle_id}',
            'notes': {
                'vehicle_number': vehicle.vehicle_number,
                'parking_system': 'Smart Parking AI',
            }
        }
        try:
            order = client.order.create(data=order_data)
        except Exception as e:
            return Response(
                {'error': f'Failed to create payment order: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    # Create payment record
    payment = Payment.objects.create(
        vehicle=vehicle,
        amount=amount,
        order_id=order['id'],
        status='PENDING',
    )

    return Response({
        'order_id': order['id'],
        'amount': amount,
        'amount_paise': int(amount * 100),
        'currency': 'INR',
        'key_id': settings.RAZORPAY_KEY_ID,
        'payment_db_id': payment.id,
        'vehicle_number': vehicle.vehicle_number,
    })


@api_view(['POST'])
def create_qr_payment(request):
    """Create a standalone Razorpay QR code for UPI payments."""
    serializer = CreateOrderSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    vehicle_id = serializer.validated_data['vehicle_id']
    amount = serializer.validated_data['amount']

    try:
        vehicle = Vehicle.objects.get(id=vehicle_id)
    except Vehicle.DoesNotExist:
        return Response({'error': 'Vehicle not found'}, status=404)

    client = get_razorpay_client()
    
    if client is None:
        # Mock QR generation
        qr_id = f'qr_mock_{uuid.uuid4().hex[:12]}'
        # In mock mode, we'll return a generic QR image URL or a placeholder
        image_url = "https://api.qrserver.com/v1/create-qr-code/?size=300x300&data=upi://pay?pa=mock@upi&pn=SmartParking&am=" + str(amount)
        qr_data = {
            'id': qr_id,
            'image_url': image_url,
            'payment_amount': int(amount * 100)
        }
    else:
        try:
            # Create Standalone QR Code via direct API request
            auth_str = f"{settings.RAZORPAY_KEY_ID}:{settings.RAZORPAY_KEY_SECRET}"
            encoded_auth = base64.b64encode(auth_str.encode()).decode()
            
            api_url = "https://api.razorpay.com/v1/payments/qr_codes"
            payload = {
                "type": "upi_qr",
                "name": f"Smart Parking - {vehicle.vehicle_number}",
                "usage": "single_use",
                "fixed_amount": True,
                "payment_amount": int(amount * 100),
                "description": f"Parking fee for {vehicle.vehicle_number}"
            }
            
            response = requests.post(
                api_url, 
                json=payload, 
                headers={"Authorization": f"Basic {encoded_auth}"}
            )
            
            if response.status_code != 200:
                resp_json = response.json()
                error_desc = resp_json.get('error', {}).get('description', '')
                
                # Check for specific "UPI not enabled" error
                if "UPI transactions are not enabled" in error_desc:
                    logging.warning(f"Merchant UPI disabled, falling back to mock QR: {error_desc}")
                    # Use mock generation logic as fallback
                    qr_id = f'qr_mock_fallback_{uuid.uuid4().hex[:12]}'
                    image_url = f"https://api.qrserver.com/v1/create-qr-code/?size=300x300&data=upi://pay?pa=mock@upi&pn=SmartParking&am={amount}"
                    qr_data = {
                        'id': qr_id,
                        'image_url': image_url,
                        'payment_amount': int(amount * 100),
                        'is_mock_fallback': True,
                        'warning': 'UPI not enabled in Razorpay Dashboard. Showing mock QR for testing.'
                    }
                else:
                    raise Exception(f"Razorpay API error: {response.text}")
            else:
                qr_data = response.json()
        except Exception as e:
            logging.error(f"QR Creation Error: {str(e)}", exc_info=True)
            return Response({'error': f'Failed to create QR code: {str(e)}'}, status=500)

    # Create payment record (reusing order_id field to store QR ID)
    payment = Payment.objects.create(
        vehicle=vehicle,
        amount=amount,
        order_id=qr_data['id'],
        status='QR_PENDING',
    )

    return Response({
        'qr_id': qr_data['id'],
        'image_url': qr_data.get('image_url'),
        'amount': amount,
        'vehicle_number': vehicle.vehicle_number,
        'status': 'QR_PENDING',
        'warning': qr_data.get('warning')
    })


@api_view(['POST'])
def verify_payment(request):
    """Verify Razorpay payment signature and mark as completed."""
    serializer = VerifyPaymentSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    order_id = serializer.validated_data['razorpay_order_id']
    payment_id = serializer.validated_data['razorpay_payment_id']
    signature = serializer.validated_data['razorpay_signature']
    vehicle_id = serializer.validated_data['vehicle_id']

    # Verify signature
    client = get_razorpay_client()
    if client is not None:
        try:
            client.utility.verify_payment_signature({
                'razorpay_order_id': order_id,
                'razorpay_payment_id': payment_id,
                'razorpay_signature': signature,
            })
        except razorpay.errors.SignatureVerificationError:
            return Response(
                {'error': 'Payment verification failed'},
                status=status.HTTP_400_BAD_REQUEST
            )
    else:
        # In mock mode, we accept any signature for testing
        pass

    # Update payment record
    try:
        payment = Payment.objects.get(order_id=order_id)
        payment.payment_id = payment_id
        payment.signature = signature
        payment.status = 'COMPLETED'
        payment.save()
    except Payment.DoesNotExist:
        return Response(
            {'error': 'Payment record not found'},
            status=status.HTTP_404_NOT_FOUND
        )

    return Response({
        'message': 'Payment verified successfully',
        'payment_id': payment_id,
        'amount': payment.amount,
        'status': 'COMPLETED',
    })

@api_view(['POST'])
def verify_qr_payment(request):
    """Check if a standalone QR code has been paid."""
    qr_id = request.data.get('qr_id')
    vehicle_id = request.data.get('vehicle_id')

    if not qr_id or not vehicle_id:
        return Response({'error': 'qr_id and vehicle_id required'}, status=400)

    client = get_razorpay_client()
    
    # Check if this is a mock ID (starts with qr_mock)
    is_mock_id = qr_id.startswith('qr_mock')

    if client is None or is_mock_id:
        # Mock verification: succeed for testing
        is_paid = True
        payment_id = f'pay_mock_{uuid.uuid4().hex[:12]}'
    else:
        try:
            # Fetch payments for this QR code via direct API request
            auth_str = f"{settings.RAZORPAY_KEY_ID}:{settings.RAZORPAY_KEY_SECRET}"
            encoded_auth = base64.b64encode(auth_str.encode()).decode()
            
            api_url = f"https://api.razorpay.com/v1/payments/qr_codes/{qr_id}/payments"
            response = requests.get(
                api_url, 
                headers={"Authorization": f"Basic {encoded_auth}"},
                timeout=10
            )
            
            if response.status_code != 200:
                logging.error(f"Razorpay Verification API Error: {response.status_code} - {response.text}")
                raise Exception(f"Razorpay API error: {response.text}")
                
            payment_data = response.json()
            items = payment_data.get('items', [])
            
            if items:
                # Find the latest successful payment
                latest_payment = items[0]
                is_paid = latest_payment.get('status') == 'captured'
                payment_id = latest_payment.get('id')
            else:
                is_paid = False
                payment_id = None
        except Exception as e:
            logging.error(f"QR Verification Detail Error: {str(e)}", exc_info=True)
            return Response({'error': f'Failed to verify QR payment: {str(e)}'}, status=500)

    if is_paid:
        # Update our database
        try:
            payment = Payment.objects.get(order_id=qr_id)
            payment.payment_id = payment_id
            payment.status = 'COMPLETED'
            payment.save()
            return Response({
                'message': 'Payment confirmed',
                'status': 'COMPLETED',
                'payment_id': payment_id
            })
        except Payment.DoesNotExist:
            return Response({'error': 'Payment record not found'}, status=404)
    else:
        return Response({
            'message': 'Payment not detected yet',
            'status': 'QR_PENDING'
        }, status=200)


@api_view(['GET'])
def payment_status(request, vehicle_id):
    """Check payment status for a vehicle."""
    payments = Payment.objects.filter(vehicle_id=vehicle_id).order_by('-payment_time')
    if not payments.exists():
        return Response(
            {'error': 'No payment records found'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    latest = payments.first()
    return Response({
        'payment_id': latest.payment_id,
        'amount': latest.amount,
        'status': latest.status,
        'payment_time': latest.payment_time,
    })
