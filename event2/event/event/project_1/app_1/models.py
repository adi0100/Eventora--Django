from django.db import models
from datetime import datetime
from django.conf import settings
from django.contrib.auth.models import AbstractUser

# Create your models here.
class CustomUser(AbstractUser):
    phone_number=models.CharField(max_length=10)
    email = models.EmailField(unique=True)
    profile_image = models.ImageField(upload_to="profile_images/", blank=True, null=True)

    def __str__(self):
        return self.username


class StaffRequest(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    status = models.CharField(
        max_length=20,
        choices=[
            ('pending', 'Pending'),
            ('approved', 'Approved'),
            ('rejected', 'Rejected')
        ],
        default='pending'
    )
    requested_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.user.username





VENUE_TYPE_CHOICES = [
    ('open', 'Open stage'),
    ('closed', 'Hall'),
]

AUDIENCE_CHOICES =[
    ('college students','college students'),
    ('public','Public')
]


BOOKING_TYPE = [
    ('ticket', 'Tickets Available'),
    ('free', 'Free Entry'),
]

BOOKING_STATUS = [
    ("confirmed", "Confirmed"),
    ("cancel_pending", "Cancellation Pending"),
    ("cancelled", "Cancelled"),
    ("cancel_rejected", "Cancellation Rejected"),
    ("event_cancelled_by_host", "Event Cancelled by Host"),
]

EVENT_STATUS = [
    ("active", "Active"),
    ("cancelled", "Cancelled"),
]



class Event(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    category = models.ForeignKey("EventCategory", on_delete=models.CASCADE)

    venue = models.CharField(max_length=200)
    venue_type = models.CharField(max_length=10, choices=VENUE_TYPE_CHOICES, default='open')

    audience_type = models.CharField(
        max_length=100,
        choices=AUDIENCE_CHOICES,
        default='college students'
    )



    booking_type = models.CharField(
        max_length=10,
        choices=BOOKING_TYPE
    )
    event_status = models.CharField(max_length=20, choices=EVENT_STATUS, default="active")
    cancelled_reason = models.TextField(blank=True, null=True)
    cancelled_at = models.DateTimeField(blank=True, null=True)
    host_updated_at = models.DateTimeField(blank=True, null=True)
    cancellation_available = models.BooleanField(default=False)
    cancellation_guidelines = models.TextField(blank=True, null=True)

    location = models.CharField(max_length=100)
    district = models.ForeignKey('District', on_delete=models.CASCADE)
    ticket_price = models.DecimalField(max_digits=8, decimal_places=2)

    organizer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="events"
    )

    company=models.CharField(max_length=100)
    email=models.EmailField()
    phone_number=models.CharField(max_length=10)

    special_instructions=models.TextField(blank=True, null=True)


    date = models.DateField()
    end_date = models.DateField(blank=True, null=True)
    start_time = models.TimeField()
    end_time = models.TimeField()

    image = models.ImageField(upload_to="event_images/", blank=True, null=True)
    total_seats = models.PositiveIntegerField(blank=True, null=True)

    initial_seats = models.PositiveIntegerField()

    # def clean(self):
    #     if self.booking_type == "free":
    #         self.ticket_price = 0
    #         self.total_seats = None

    @property
    def duration(self):
        start = datetime.combine(self.date, self.start_time)
        end_date = self.end_date or self.date
        end = datetime.combine(end_date, self.end_time)

        diff = end - start
        total_minutes = int(diff.total_seconds() // 60)
        hours, minutes = divmod(total_minutes, 60)

        return f"{hours}h {minutes}m"

    @property
    def display_end_date(self):
        return self.end_date or self.date


    def __str__(self):
        return self.title





class District(models.Model):
    name = models.CharField(max_length=200)

    def __str__(self):
        return self.name


class EventCategory(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


from django.db import models
from django.conf import settings

class Booking(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="bookings"
    )

    event = models.ForeignKey(
        Event,
        on_delete=models.CASCADE,
        related_name="bookings"
    )



    quantity = models.PositiveIntegerField()
    price_per_ticket = models.DecimalField(max_digits=8, decimal_places=2)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=30, choices=BOOKING_STATUS, default="confirmed")
    cancellation_requested_at = models.DateTimeField(blank=True, null=True)
    cancellation_user_reason = models.TextField(blank=True, null=True)
    cancellation_host_reason = models.TextField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} → {self.event.title} (₹{self.total_amount})"


class Notification(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notifications",
    )
    event = models.ForeignKey(
        Event,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="notifications",
    )
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user.username} - {self.message[:40]}"


class SearchHistory(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    query = models.CharField(max_length=255)
    searched_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-searched_at']

    def __str__(self):
        return f"{self.user.username} searched {self.query}"



