from django.utils import timezone
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from parking.models import ParkingSlot, Vehicle
from payments.models import Payment
from .predictor import predict_occupancy_24h, get_peak_hours, get_revenue_forecast


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def occupancy_predictions(request):
    """Get 24-hour occupancy predictions."""
    try:
        total = ParkingSlot.objects.count()
        occupied = ParkingSlot.objects.filter(status='OCCUPIED').count()
        current_occupancy = (occupied / total * 100) if total > 0 else 0

        predictions = predict_occupancy_24h(current_occupancy)

        return Response({
            'current_occupancy': round(current_occupancy, 1),
            'total_slots': total,
            'occupied_slots': occupied,
            'predictions': predictions,
        })
    except Exception as e:
        import logging
        logging.exception("Occupancy Prediction Error")
        return Response(
            {'error': f'Analytics prediction failed: {str(e)}'},
            status=400
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def peak_hours(request):
    """Get peak hour analysis for today."""
    try:
        result = get_peak_hours()
        return Response(result)
    except Exception as e:
        import logging
        logging.exception("Peak Hours Analytics Error")
        return Response(
            {'error': f'Peak hour analysis failed: {str(e)}'},
            status=400
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def revenue_analytics(request):
    """Get revenue analytics and forecast."""
    from django.conf import settings

    # Historical revenue
    today = timezone.now().date()
    
    # Daily revenue for last 7 days
    daily_revenue = []
    for i in range(7):
        date = today - timezone.timedelta(days=i)
        day_revenue = sum(
            p.amount for p in Payment.objects.filter(
                payment_time__date=date,
                status='COMPLETED'
            )
        )
        daily_revenue.append({
            'date': date.strftime('%Y-%m-%d'),
            'day': date.strftime('%a'),
            'revenue': day_revenue,
        })

    daily_revenue.reverse()

    # Total stats
    total_revenue = sum(p.amount for p in Payment.objects.filter(status='COMPLETED'))
    today_revenue = sum(
        p.amount for p in Payment.objects.filter(
            payment_time__date=today, status='COMPLETED'
        )
    )

    # Forecast
    try:
        forecast = get_revenue_forecast(
            rate_per_hour=settings.PARKING_RATE_PER_HOUR,
            total_slots=settings.TOTAL_PARKING_SLOTS,
        )
    except Exception as e:
        forecast = {'error': f'Revenue forecast failed: {str(e)}'}

    return Response({
        'total_revenue': total_revenue,
        'today_revenue': today_revenue,
        'daily_revenue': daily_revenue,
        'forecast': forecast,
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def analytics_summary(request):
    """Get comprehensive analytics summary."""
    total_slots = ParkingSlot.objects.count()
    occupied = ParkingSlot.objects.filter(status='OCCUPIED').count()
    
    today = timezone.now().date()
    today_entries = Vehicle.objects.filter(entry_time__date=today).count()
    today_exits = Vehicle.objects.filter(exit_time__date=today).count()
    total_vehicles = Vehicle.objects.count()
    
    return Response({
        'total_slots': total_slots,
        'occupied_slots': occupied,
        'available_slots': total_slots - occupied,
        'occupancy_rate': round((occupied / total_slots * 100), 1) if total_slots > 0 else 0,
        'today_entries': today_entries,
        'today_exits': today_exits,
        'total_vehicles_served': total_vehicles,
    })
