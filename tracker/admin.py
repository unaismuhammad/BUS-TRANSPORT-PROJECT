from django.contrib import admin
from .models import Route, Stop, Bus, BusLocation, Notification

@admin.register(Route)
class RouteAdmin(admin.ModelAdmin):
    list_display = ('name', 'start_point', 'destination')

@admin.register(Stop)
class StopAdmin(admin.ModelAdmin):
    list_display = ('name', 'route', 'order')
    list_filter = ('route',)

@admin.register(Bus)
class BusAdmin(admin.ModelAdmin):
    list_display = ('bus_number', 'bus_name', 'route', 'status')
    list_filter = ('status', 'route')
    search_fields = ('bus_number', 'bus_name')

@admin.register(BusLocation)
class BusLocationAdmin(admin.ModelAdmin):
    list_display = ('bus', 'current_stop', 'next_stop', 'progress_percentage', 'last_updated')

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('title', 'notification_type', 'created_at', 'is_active')
    list_filter = ('notification_type', 'is_active')
