from django.db import models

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
