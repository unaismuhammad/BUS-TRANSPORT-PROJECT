from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('bus/<int:bus_id>/', views.bus_detail, name='bus_detail'),
    path('route/<int:route_id>/', views.route_detail, name='route_detail'),
    path('routes/', views.routes_list, name='routes'),
    path('notifications/', views.notifications_list, name='notifications'),
]
