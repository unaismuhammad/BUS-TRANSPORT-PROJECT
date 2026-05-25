from django.shortcuts import render, get_object_or_404
from .models import Bus, Route, Notification, Stop

def home(request):
    from_point = request.GET.get('from', '').strip()
    to_point = request.GET.get('to', '').strip()
    bus_no = request.GET.get('bus_no', '').strip()
    
    buses = Bus.objects.all().select_related('route', 'location', 'location__current_stop', 'location__next_stop')
    
    if from_point:
        from django.db.models import Q
        buses = buses.filter(
            Q(route__start_point__icontains=from_point) | 
            Q(route__destination__icontains=from_point) | 
            Q(route__stops__name__icontains=from_point)
        ).distinct()
    if to_point:
        from django.db.models import Q
        buses = buses.filter(
            Q(route__start_point__icontains=to_point) | 
            Q(route__destination__icontains=to_point) | 
            Q(route__stops__name__icontains=to_point)
        ).distinct()
    if bus_no:
        from django.db.models import Q
        buses = buses.filter(
            Q(bus_number__icontains=bus_no) | 
            Q(bus_name__icontains=bus_no)
        ).distinct()
        
    notifications = Notification.objects.filter(is_active=True).order_by('-created_at')[:3]
    context = {
        'buses': buses,
        'notifications': notifications,
        'active_page': 'home',
        'from_point': from_point,
        'to_point': to_point,
        'bus_no': bus_no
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
    routes = Route.objects.all().prefetch_related('stops')
    context = {
        'routes': routes,
        'active_page': 'routes'
    }
    return render(request, 'routes.html', context)

def notifications_list(request):
    notifications = Notification.objects.filter(is_active=True).order_by('-created_at')
    context = {
        'notifications': notifications,
        'active_page': 'notifications'
    }
    return render(request, 'notifications.html', context)
