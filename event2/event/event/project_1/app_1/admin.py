from django.contrib import admin

from .models import StaffRequest,EventCategory,District,CustomUser,Event,Booking
# Register your models here.

admin.site.register(StaffRequest)
admin.site.register(Event)

admin.site.register(EventCategory)
admin.site.register(District)
admin.site.register(CustomUser)
admin.site.register(Booking)
