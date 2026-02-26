from django.core.management.base import BaseCommand
from django.conf import settings
from parking.models import ParkingSlot


class Command(BaseCommand):
    help = 'Initialize parking slots'

    def handle(self, *args, **options):
        total = settings.TOTAL_PARKING_SLOTS
        existing = ParkingSlot.objects.count()

        if existing >= total:
            self.stdout.write(
                self.style.WARNING(f'{existing} slots already exist. Skipping initialization.')
            )
            return

        slots_to_create = total - existing
        slots = []
        for i in range(existing + 1, total + 1):
            slot_number = f"P{str(i).zfill(3)}"
            if not ParkingSlot.objects.filter(slot_number=slot_number).exists():
                slots.append(ParkingSlot(slot_number=slot_number))

        ParkingSlot.objects.bulk_create(slots)
        self.stdout.write(
            self.style.SUCCESS(f'Successfully created {len(slots)} parking slots (Total: {total})')
        )
