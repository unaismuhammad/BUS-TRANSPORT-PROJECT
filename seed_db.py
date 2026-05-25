import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_transport.settings')
django.setup()

from tracker.models import Route, Stop, Bus, BusLocation, Notification

def seed_data():
    # 1. Clear existing data
    Notification.objects.all().delete()
    BusLocation.objects.all().delete()
    Bus.objects.all().delete()
    Stop.objects.all().delete()
    Route.objects.all().delete()

    # 2. Create Routes
    r1 = Route.objects.create(name="Express 101", start_point="Central Station", destination="Airport")
    r2 = Route.objects.create(name="City Loop", start_point="Downtown", destination="University")
    r3 = Route.objects.create(name="Sunrise Route", start_point="East Side", destination="West Pier")

    # 3. Create Stops
    stops_r1 = ["Central Station", "Business District", "East Wing", "Airport"]
    for i, s_name in enumerate(stops_r1):
        Stop.objects.create(route=r1, name=s_name, order=i)

    stops_r2 = ["Downtown", "Central Park", "Library", "Medical Center", "University"]
    for i, s_name in enumerate(stops_r2):
        Stop.objects.create(route=r2, name=s_name, order=i)

    stops_r3 = ["East Side", "Bridge Ave", "Market Square", "West Pier"]
    for i, s_name in enumerate(stops_r3):
        Stop.objects.create(route=r3, name=s_name, order=i)

    # 4. Create Buses
    b1 = Bus.objects.create(bus_number="B-1001", bus_name="Aero shuttle", route=r1, status="RUNNING")
    b2 = Bus.objects.create(bus_number="B-2005", bus_name="City Glide", route=r2, status="DELAYED")
    b3 = Bus.objects.create(bus_number="B-3012", bus_name="Ocean Breeze", route=r3, status="RUNNING")

    # 5. Create Bus Locations
    s1_1 = r1.stops.get(order=1)
    s1_2 = r1.stops.get(order=2)
    BusLocation.objects.create(bus=b1, current_stop=s1_1, next_stop=s1_2, progress_percentage=45)

    s2_0 = r2.stops.get(order=0)
    s2_1 = r2.stops.get(order=1)
    BusLocation.objects.create(bus=b2, current_stop=s2_0, next_stop=s2_1, progress_percentage=10)

    s3_2 = r3.stops.get(order=2)
    s3_3 = r3.stops.get(order=3)
    BusLocation.objects.create(bus=b3, current_stop=s3_2, next_stop=s3_3, progress_percentage=85)

    # 6. Create Notifications
    Notification.objects.create(
        title="Heavy Rain Delay",
        message="Buses on Route City Loop are experiencing 15-minute delays due to heavy rainfall downtown.",
        notification_type="WEATHER"
    )
    Notification.objects.create(
        title="Bus B-1002 Maintenance",
        message="Bus B-1002 is currently off-service for routine maintenance. Service will resume shortly.",
        notification_type="MAINTENANCE"
    )
    Notification.objects.create(
        title="New Airport Express Route",
        message="Starting next week, Express 101 will have increased frequency during peak hours.",
        notification_type="GENERAL"
    )

    print("Database seeded successfully!")

if __name__ == "__main__":
    seed_data()
