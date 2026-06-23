from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.contrib import messages
from django.db.models import Q
from .models import Bus, Route, Notification, Stop, Booking, Passenger
import datetime

def home(request):
    from_point = request.GET.get('from', '').strip()
    to_point = request.GET.get('to', '').strip()
    bus_no = request.GET.get('bus_no', '').strip()
    date_str = request.GET.get('date', '').strip()
    
    # Default to today if date not specified
    if not date_str:
        date_str = datetime.date.today().strftime('%Y-%m-%d')
    try:
        travel_date = datetime.datetime.strptime(date_str, '%Y-%m-%d').date()
    except ValueError:
        travel_date = datetime.date.today()
        date_str = travel_date.strftime('%Y-%m-%d')

    buses = Bus.objects.all().select_related('route', 'location', 'location__current_stop', 'location__next_stop')
    
    if from_point and to_point:
        buses = buses.filter(
            route__start_point__icontains=from_point,
            route__destination__icontains=to_point
        )
    else:
        if from_point:
            buses = buses.filter(
                Q(route__start_point__icontains=from_point) | 
                Q(route__stops__name__icontains=from_point)
            ).distinct()
        if to_point:
            buses = buses.filter(
                Q(route__destination__icontains=to_point) | 
                Q(route__stops__name__icontains=to_point)
            ).distinct()
            
    if bus_no:
        buses = buses.filter(
            Q(bus_number__icontains=bus_no) | 
            Q(bus_name__icontains=bus_no)
        ).distinct()
        
    # Calculate available seats for each bus on this date
    for bus in buses:
        booked_seats_count = Passenger.objects.filter(
            booking__bus=bus,
            booking__travel_date=travel_date,
            booking__status='CONFIRMED'
        ).count()
        bus.available_seats_count = max(0, bus.total_seats - booked_seats_count)
        
    notifications = Notification.objects.filter(is_active=True).order_by('-created_at')[:3]
    
    # Fetch booking history for the booking ticket page
    if request.user.is_authenticated:
        bookings = Booking.objects.filter(user=request.user).order_by('-booking_date')
    else:
        booking_ids = request.session.get('booking_ids', [])
        bookings = Booking.objects.filter(id__in=booking_ids).order_by('-booking_date')

    context = {
        'buses': buses,
        'notifications': notifications,
        'active_page': 'home',
        'from_point': from_point,
        'to_point': to_point,
        'bus_no': bus_no,
        'date_str': date_str,
        'travel_date': travel_date,
        'bookings': bookings,
    }
    return render(request, 'index.html', context)

def bus_detail(request, bus_id):
    bus = get_object_or_404(Bus.objects.select_related('route', 'location'), pk=bus_id)
    stops = bus.route.stops.all()
    context = {
        'bus': bus,
        'stops': stops,
        'active_page': 'home'
    }
    return render(request, 'bus_detail.html', context)

def route_detail(request, route_id):
    route = get_object_or_404(Route.objects.prefetch_related('stops'), pk=route_id)
    context = {
        'route': route,
        'active_page': 'routes'
    }
    return render(request, 'route_detail.html', context)

def routes_list(request):
    search_query = request.GET.get('search', '').strip()
    routes = Route.objects.all().prefetch_related('stops')
    if search_query:
        routes = routes.filter(
            Q(name__icontains=search_query) |
            Q(start_point__icontains=search_query) |
            Q(destination__icontains=search_query) |
            Q(stops__name__icontains=search_query)
        ).distinct()
    context = {
        'routes': routes,
        'active_page': 'routes',
        'search_query': search_query
    }
    return render(request, 'routes.html', context)

def notifications_list(request):
    notifications = Notification.objects.filter(is_active=True).order_by('-created_at')
    context = {
        'notifications': notifications,
        'active_page': 'notifications'
    }
    return render(request, 'notifications.html', context)

# JSON API to fetch booked seats for a bus on a date
def get_booked_seats(request):
    bus_id = request.GET.get('bus_id')
    date_str = request.GET.get('date')
    if not bus_id or not date_str:
        return JsonResponse({'error': 'Missing parameters'}, status=400)
    
    try:
        travel_date = datetime.datetime.strptime(date_str, '%Y-%m-%d').date()
    except ValueError:
        return JsonResponse({'error': 'Invalid date format'}, status=400)
        
    passengers = Passenger.objects.filter(
        booking__bus_id=bus_id,
        booking__travel_date=travel_date,
        booking__status='CONFIRMED'
    )
    booked_seats = [p.seat_number for p in passengers]
    return JsonResponse({'booked_seats': booked_seats})

# Checkout page for entering passenger info
def book_seats(request):
    if request.method == 'GET':
        bus_id = request.GET.get('bus_id')
        date_str = request.GET.get('date')
        seats_str = request.GET.get('seats', '')
        boarding_point = request.GET.get('boarding_point', '')
        dropping_point = request.GET.get('dropping_point', '')
        
        if not bus_id or not date_str or not seats_str:
            messages.error(request, "Invalid booking request.")
            return redirect('home')
            
        bus = get_object_or_404(Bus, pk=bus_id)
        seats = [s.strip() for s in seats_str.split(',') if s.strip()]
        
        # Double check if any of these seats got booked in the meantime
        try:
            travel_date = datetime.datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            messages.error(request, "Invalid date.")
            return redirect('home')
            
        already_booked = Passenger.objects.filter(
            booking__bus=bus,
            booking__travel_date=travel_date,
            booking__status='CONFIRMED',
            seat_number__in=seats
        ).values_list('seat_number', flat=True)
        
        if already_booked:
            messages.error(request, f"Seats {', '.join(already_booked)} are already booked. Please choose other seats.")
            return redirect(f"/?from={bus.route.start_point}&to={bus.route.destination}&date={date_str}")
            
        total_fare = bus.fare * len(seats)
        context = {
            'bus': bus,
            'date_str': date_str,
            'travel_date': travel_date,
            'seats': seats,
            'boarding_point': boarding_point,
            'dropping_point': dropping_point,
            'total_fare': total_fare
        }
        return render(request, 'book.html', context)
        
    elif request.method == 'POST':
        bus_id = request.POST.get('bus_id')
        date_str = request.POST.get('date')
        seats_str = request.POST.get('seats', '')
        boarding_point = request.POST.get('boarding_point', '')
        dropping_point = request.POST.get('dropping_point', '')
        email = request.POST.get('email', '').strip()
        phone = request.POST.get('phone', '').strip()
        
        bus = get_object_or_404(Bus, pk=bus_id)
        seats = [s.strip() for s in seats_str.split(',') if s.strip()]
        
        try:
            travel_date = datetime.datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            messages.error(request, "Invalid travel date.")
            return redirect('home')
            
        # Re-verify availability
        already_booked = Passenger.objects.filter(
            booking__bus=bus,
            booking__travel_date=travel_date,
            booking__status='CONFIRMED',
            seat_number__in=seats
        ).exists()
        
        if already_booked:
            messages.error(request, "One or more of your selected seats have just been booked. Please try again.")
            return redirect(f"/?from={bus.route.start_point}&to={bus.route.destination}&date={date_str}")
            
        total_fare = bus.fare * len(seats)
        
        # Create Booking
        booking = Booking.objects.create(
            user=request.user if request.user.is_authenticated else None,
            bus=bus,
            travel_date=travel_date,
            email=email,
            phone=phone,
            boarding_point=boarding_point,
            dropping_point=dropping_point,
            total_fare=total_fare,
            status='CONFIRMED'
        )
        
        # Create Passengers
        for seat in seats:
            p_name = request.POST.get(f'name_{seat}', '').strip()
            p_age = request.POST.get(f'age_{seat}', '').strip()
            p_gender = request.POST.get(f'gender_{seat}', '').strip()
            
            Passenger.objects.create(
                booking=booking,
                name=p_name if p_name else f"Passenger {seat}",
                age=int(p_age) if p_age.isdigit() else 25,
                gender=p_gender if p_gender in ['M', 'F', 'O'] else 'M',
                seat_number=seat
            )
            
        # Store booking ID in session for guests to access history
        if not request.user.is_authenticated:
            booking_ids = request.session.get('booking_ids', [])
            booking_ids.append(booking.id)
            request.session['booking_ids'] = booking_ids
            
        messages.success(request, "Ticket booked successfully!")
        return redirect('booking_confirmation', booking_id=booking.id)

def booking_confirmation(request, booking_id):
    booking = get_object_or_404(Booking.objects.select_related('bus', 'bus__route'), pk=booking_id)
    passengers = booking.passengers.all()
    context = {
        'booking': booking,
        'passengers': passengers,
        'active_page': 'bookings'
    }
    return render(request, 'booking_confirmation.html', context)

def my_bookings(request):
    if request.user.is_authenticated:
        bookings = Booking.objects.filter(user=request.user).order_by('-booking_date')
    else:
        booking_ids = request.session.get('booking_ids', [])
        bookings = Booking.objects.filter(id__in=booking_ids).order_by('-booking_date')
        
    context = {
        'bookings': bookings,
        'active_page': 'bookings'
    }
    return render(request, 'my_bookings.html', context)

def cancel_booking(request, booking_id):
    booking = get_object_or_404(Booking, pk=booking_id)
    
    # Simple auth/session check for security
    if request.user.is_authenticated:
        if booking.user != request.user:
            messages.error(request, "Permission denied.")
            return redirect('my_bookings')
    else:
        booking_ids = request.session.get('booking_ids', [])
        if booking.id not in booking_ids:
            messages.error(request, "Permission denied.")
            return redirect('my_bookings')
            
    booking.status = 'CANCELLED'
    booking.save()
    messages.success(request, "Booking cancelled successfully.")
    return redirect('my_bookings')
