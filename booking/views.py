from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import Barber, Service, Appointment
from .utils import get_available_slots
import datetime

# 1. Landing Page Jahan Services dikhengi
def home(request):
    services = Service.objects.all()
    barbers = Barber.objects.filter(is_active=True)
    return render(request, 'booking/home.html', {'services': services, 'barbers': barbers})

# 2. Appointment Booking Page (Yahan login zaroori hai)
@login_required
def book_appointment(request):
    barbers = Barber.objects.filter(is_active=True)
    services = Service.objects.all()
    
    selected_barber_id = request.GET.get('barber')
    selected_date_str = request.GET.get('date')
    slots = []

    # Agar user ne barber aur date select kar li hai, toh slots fetch karo
    if selected_barber_id and selected_date_str:
        try:
            barber = Barber.objects.get(id=selected_barber_id)
            date = datetime.datetime.strptime(selected_date_str, '%Y-%m-%d').date()
            slots = get_available_slots(barber, date)
        except Barber.DoesNotExist:
            pass

    # Jab user final form submit (POST) karega
    if request.method == 'POST':
        barber_id = request.POST.get('barber')
        service_id = request.POST.get('service')
        date_str = request.POST.get('date')
        time_str = request.POST.get('time')

        Appointment.objects.create(
            client=request.user,
            barber_id=barber_id,
            service_id=service_id,
            date=datetime.datetime.strptime(date_str, '%Y-%m-%d').date(),
            start_time=datetime.datetime.strptime(time_str, '%H:%M').time(),
        )
        return redirect('user_dashboard')

    context = {
        'barbers': barbers,
        'services': services,
        'slots': slots,
        'selected_barber': selected_barber_id,
        'selected_date': selected_date_str,
    }
    return render(request, 'booking/book.html', context)

# 3. User Dashboard jahan apni bookings dikhengi
@login_required
def user_dashboard(request):
    bookings = Appointment.objects.filter(client=request.user).order_by('-date')
    return render(request, 'booking/dashboard.html', {'bookings': bookings})