import datetime
from .models import Appointment

def get_available_slots(barber, date):
    shop_open = datetime.time(9, 0)     # Subah 9:00 AM open
    shop_close = datetime.time(19, 0)   # Shaam 7:00 PM close
    slot_duration = datetime.timedelta(minutes=30) # Har slot 30 min ka hoga

    # Us din ke saare active bookings nikalem
    booked_appointments = Appointment.objects.filter(
        barber=barber,
        date=date,
        status__in=['PENDING', 'CONFIRMED']
    )

    current_time = datetime.datetime.combine(date, shop_open)
    end_time = datetime.datetime.combine(date, shop_close)
    slots = []

    while current_time + slot_duration <= end_time:
        slot_start = current_time.time()
        slot_end = (current_time + slot_duration).time()

        # Check karein ki is time frame me pehle se koi booking toh nahi hai
        is_booked = booked_appointments.filter(
            start_time__lt=slot_end,
            end_time__gt=slot_start
        ).exists()

        slots.append({
            'time': slot_start.strftime('%H:%M'),
            'available': not is_booked
        })

        current_time += slot_duration

    return slots