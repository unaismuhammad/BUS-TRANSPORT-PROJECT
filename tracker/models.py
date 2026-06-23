from django.db import models
from django.contrib.auth.models import User

class Route(models.Model):
    name = models.CharField(max_length=100)
    start_point = models.CharField(max_length=100)
    destination = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.name} ({self.start_point} to {self.destination})"

class Stop(models.Model):
    route = models.ForeignKey(Route, related_name='stops', on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    order = models.PositiveIntegerField()

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"{self.name} (Route: {self.route.name})"

class Bus(models.Model):
    STATUS_CHOICES = [
        ('RUNNING', 'Running'),
        ('DELAYED', 'Delayed'),
        ('ARRIVED', 'Arrived'),
        ('MAINTENANCE', 'Maintenance'),
    ]
    bus_number = models.CharField(max_length=20, unique=True)
    bus_name = models.CharField(max_length=100)
    route = models.ForeignKey(Route, related_name='buses', on_delete=models.CASCADE)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='RUNNING')
    
    # Booking & Schedule details
    operator_name = models.CharField(max_length=100, default="RedBus Express")
    bus_type = models.CharField(max_length=100, default="AC Seater (2+2)")
    departure_time = models.TimeField(default="08:00:00")
    arrival_time = models.TimeField(default="12:00:00")
    fare = models.DecimalField(max_digits=10, decimal_places=2, default=500.00)
    rating = models.DecimalField(max_digits=3, decimal_places=1, default=4.2)
    amenities = models.CharField(max_length=255, default="Charging Point, Wi-Fi, Water Bottle")
    total_seats = models.IntegerField(default=40)
    
    def __str__(self):
        return f"{self.bus_number} - {self.bus_name}"

class BusLocation(models.Model):
    bus = models.OneToOneField(Bus, related_name='location', on_delete=models.CASCADE)
    current_stop = models.ForeignKey(Stop, related_name='current_buses', on_delete=models.SET_NULL, null=True, blank=True)
    next_stop = models.ForeignKey(Stop, related_name='next_buses', on_delete=models.SET_NULL, null=True, blank=True)
    progress_percentage = models.IntegerField(default=0) # 0 to 100 between current and next stop
    last_updated = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Location of {self.bus.bus_name}"

class Notification(models.Model):
    TYPE_CHOICES = [
        ('DELAY', 'Route Delay'),
        ('MAINTENANCE', 'Bus Maintenance'),
        ('WEATHER', 'Weather Alert'),
        ('GENERAL', 'General Info'),
    ]
    title = models.CharField(max_length=200)
    message = models.TextField()
    notification_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default='GENERAL')
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.title

class Booking(models.Model):
    STATUS_CHOICES = [
        ('CONFIRMED', 'Confirmed'),
        ('CANCELLED', 'Cancelled'),
    ]
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    bus = models.ForeignKey(Bus, on_delete=models.CASCADE, related_name='bookings')
    travel_date = models.DateField()
    email = models.EmailField()
    phone = models.CharField(max_length=15)
    boarding_point = models.CharField(max_length=100)
    dropping_point = models.CharField(max_length=100)
    total_fare = models.DecimalField(max_digits=10, decimal_places=2)
    booking_date = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='CONFIRMED')

    def __str__(self):
        return f"Booking #{self.id} - {self.bus.bus_name} on {self.travel_date}"

class Passenger(models.Model):
    GENDER_CHOICES = [
        ('M', 'Male'),
        ('F', 'Female'),
        ('O', 'Other'),
    ]
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name='passengers')
    name = models.CharField(max_length=100)
    age = models.IntegerField()
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES)
    seat_number = models.CharField(max_length=10)

    def __str__(self):
        return f"{self.name} - Seat {self.seat_number}"
