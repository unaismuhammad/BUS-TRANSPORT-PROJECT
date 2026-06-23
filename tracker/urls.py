from django.urls import path
from . import views

urlpatterns = [
    path('', views.routes_list, name='routes'),
    path('booking/', views.home, name='home'),
    path('bus/<int:bus_id>/', views.bus_detail, name='bus_detail'),
    path('route/<int:route_id>/', views.route_detail, name='route_detail'),
    path('notifications/', views.notifications_list, name='notifications'),
    path('api/booked-seats/', views.get_booked_seats, name='get_booked_seats'),
    path('book/', views.book_seats, name='book_seats'),
    path('booking-confirmation/<int:booking_id>/', views.booking_confirmation, name='booking_confirmation'),
    path('my-bookings/', views.my_bookings, name='my_bookings'),
    path('cancel-booking/<int:booking_id>/', views.cancel_booking, name='cancel_booking'),
]
