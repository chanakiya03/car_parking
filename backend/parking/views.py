import math
import string
import random
from django.utils import timezone
from django.conf import settings
from django.db.models import Count, Q
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response

from .models import ParkingSlot, Vehicle
from .serializers import (
    EntryRequestSerializer,
    ExitRequestSerializer,
    VehicleSerializer,
    ParkingSlotSerializer,
)


def generate_password(length=8):
    """Generate a secure random password for vehicle entry."""
    characters = string.ascii_uppercase + string.digits
    return ''.join(random.choices(characters, k=length))


def calculate_bill(entry_time, exit_time):
    """Calculate parking bill: ceil(minutes/60) * rate_per_hour."""
    duration = exit_time - entry_time
    total_minutes = duration.total_seconds() / 60
    hours = math.ceil(total_minutes / 60)
    if hours < 1:
        hours = 1
    amount = hours * settings.PARKING_RATE_PER_HOUR
    return total_minutes, amount


@api_view(['POST'])
@permission_classes([AllowAny])
def auto_entry(request):
    """Automatic vehicle entry using ANPR-detected number plate."""
    serializer = EntryRequestSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    vehicle_number = "".join(serializer.validated_data['vehicle_number'].split()).upper()

    # Check if vehicle already parked
    active = Vehicle.objects.filter(vehicle_number=vehicle_number, status='ACTIVE').first()
    if active:
        return Response(
            {'error': f'Vehicle {vehicle_number} is already parked in slot {active.slot.slot_number}'},
            status=status.HTTP_400_BAD_REQUEST
        )

    # Find available slot
    slot = ParkingSlot.objects.filter(status='AVAILABLE').first()
    if not slot:
        return Response(
            {'error': 'No parking slots available'},
            status=status.HTTP_400_BAD_REQUEST
        )

    # Create vehicle record
    password = generate_password()
    vehicle = Vehicle.objects.create(
        vehicle_number=vehicle_number,
        password=password,
        slot=slot,
        mode='AUTOMATIC',
        status='ACTIVE',
    )

    # Mark slot as occupied
    slot.status = 'OCCUPIED'
    slot.save()

    return Response({
        'vehicle_number': vehicle.vehicle_number,
        'slot_number': slot.slot_number,
        'password': password,
        'entry_time': vehicle.entry_time,
        'message': f'Vehicle parked successfully in slot {slot.slot_number}',
    }, status=status.HTTP_201_CREATED)


@api_view(['POST'])
@permission_classes([AllowAny])
def manual_entry(request):
    """Manual vehicle entry with user-provided vehicle number."""
    serializer = EntryRequestSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    vehicle_number = "".join(serializer.validated_data['vehicle_number'].split()).upper()

    # Check if vehicle already parked
    active = Vehicle.objects.filter(vehicle_number=vehicle_number, status='ACTIVE').first()
    if active:
        return Response(
            {'error': f'Vehicle {vehicle_number} is already parked in slot {active.slot.slot_number}'},
            status=status.HTTP_400_BAD_REQUEST
        )

    # Find available slot
    slot = ParkingSlot.objects.filter(status='AVAILABLE').first()
    if not slot:
        return Response(
            {'error': 'No parking slots available'},
            status=status.HTTP_400_BAD_REQUEST
        )

    # Create vehicle record
    password = generate_password()
    vehicle = Vehicle.objects.create(
        vehicle_number=vehicle_number,
        password=password,
        slot=slot,
        mode='MANUAL',
        status='ACTIVE',
    )

    # Mark slot as occupied
    slot.status = 'OCCUPIED'
    slot.save()

    return Response({
        'vehicle_number': vehicle.vehicle_number,
        'slot_number': slot.slot_number,
        'password': password,
        'entry_time': vehicle.entry_time,
        'message': f'Vehicle parked successfully in slot {slot.slot_number}',
    }, status=status.HTTP_201_CREATED)


@api_view(['POST'])
@permission_classes([AllowAny])
def vehicle_exit(request):
    """Process vehicle exit with billing calculation."""
    serializer = ExitRequestSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    vehicle_number = "".join(serializer.validated_data['vehicle_number'].split()).upper()
    password = serializer.validated_data['password']

    # Find active vehicle
    vehicle = Vehicle.objects.filter(
        vehicle_number=vehicle_number,
        status='ACTIVE'
    ).first()

    if not vehicle:
        return Response(
            {'error': 'No active parking record found for this vehicle'},
            status=status.HTTP_400_BAD_REQUEST
        )

    # Verify password
    if vehicle.password != password:
        return Response(
            {'error': 'Invalid password'},
            status=status.HTTP_401_UNAUTHORIZED
        )

    # Calculate bill
    exit_time = timezone.now()
    total_minutes, amount = calculate_bill(vehicle.entry_time, exit_time)

    # Update vehicle record
    vehicle.exit_time = exit_time
    vehicle.status = 'COMPLETED'
    vehicle.save()

    # Free the parking slot
    if vehicle.slot:
        vehicle.slot.status = 'AVAILABLE'
        vehicle.slot.save()

    return Response({
        'vehicle_number': vehicle.vehicle_number,
        'entry_time': vehicle.entry_time,
        'exit_time': exit_time,
        'duration_minutes': int(total_minutes),
        'amount': amount,
        'slot_number': vehicle.slot.slot_number if vehicle.slot else 'N/A',
        'vehicle_id': vehicle.id,
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def dashboard(request):
    """Get dashboard statistics."""
    total_slots = ParkingSlot.objects.count()
    occupied = ParkingSlot.objects.filter(status='OCCUPIED').count()
    available = total_slots - occupied

    # Today's stats
    today = timezone.now().date()
    today_entries = Vehicle.objects.filter(entry_time__date=today).count()
    today_exits = Vehicle.objects.filter(exit_time__date=today).count()

    # Revenue calculations
    from payments.models import Payment
    today_revenue = sum(
        p.amount for p in Payment.objects.filter(
            payment_time__date=today,
            status='COMPLETED'
        )
    )
    total_revenue = sum(
        p.amount for p in Payment.objects.filter(status='COMPLETED')
    )

    # Recent vehicles
    active_vehicles = Vehicle.objects.filter(status='ACTIVE').select_related('slot')[:10]
    active_list = VehicleSerializer(active_vehicles, many=True).data

    return Response({
        'total_slots': total_slots,
        'occupied_slots': occupied,
        'available_slots': available,
        'occupancy_rate': round((occupied / total_slots * 100), 1) if total_slots > 0 else 0,
        'today_entries': today_entries,
        'today_exits': today_exits,
        'today_revenue': today_revenue,
        'total_revenue': total_revenue,
        'active_vehicles': active_list,
    })


from django.db.models import Prefetch

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def parking_grid(request):
    """Get all parking slots for grid visualization with optimized queries."""
    active_vehicles = Vehicle.objects.filter(status='ACTIVE')
    slots = ParkingSlot.objects.prefetch_related(
        Prefetch('vehicles', queryset=active_vehicles, to_attr='active_parked_vehicle')
    ).all()
    
    data = []
    for slot in slots:
        # Use the prefetched list
        v = slot.active_parked_vehicle[0] if slot.active_parked_vehicle else None
        data.append({
            'slot_number': slot.slot_number,
            'status': slot.status,
            'vehicle_number': v.vehicle_number if v else None,
            'entry_time': v.entry_time if v else None,
        })
    return Response(data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def active_vehicles(request):
    """Get all currently parked vehicles."""
    vehicles = Vehicle.objects.filter(status='ACTIVE').select_related('slot')
    serializer = VehicleSerializer(vehicles, many=True)
    return Response(serializer.data)


