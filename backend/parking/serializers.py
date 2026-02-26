from rest_framework import serializers
from .models import ParkingSlot, Vehicle


class ParkingSlotSerializer(serializers.ModelSerializer):
    class Meta:
        model = ParkingSlot
        fields = '__all__'


class VehicleSerializer(serializers.ModelSerializer):
    slot_number = serializers.CharField(source='slot.slot_number', read_only=True)

    class Meta:
        model = Vehicle
        fields = [
            'id', 'vehicle_number', 'password', 'entry_time',
            'exit_time', 'slot', 'slot_number', 'status', 'mode'
        ]
        extra_kwargs = {
            'password': {'write_only': True},
        }


class EntryRequestSerializer(serializers.Serializer):
    vehicle_number = serializers.CharField(max_length=20)
    mode = serializers.ChoiceField(choices=['MANUAL', 'AUTOMATIC'], default='MANUAL')


class ExitRequestSerializer(serializers.Serializer):
    vehicle_number = serializers.CharField(max_length=20)
    password = serializers.CharField(max_length=20)


class EntryResponseSerializer(serializers.Serializer):
    vehicle_number = serializers.CharField()
    slot_number = serializers.CharField()
    password = serializers.CharField()
    entry_time = serializers.DateTimeField()
    message = serializers.CharField()


class ExitResponseSerializer(serializers.Serializer):
    vehicle_number = serializers.CharField()
    entry_time = serializers.DateTimeField()
    exit_time = serializers.DateTimeField()
    duration_minutes = serializers.IntegerField()
    amount = serializers.FloatField()
    slot_number = serializers.CharField()
