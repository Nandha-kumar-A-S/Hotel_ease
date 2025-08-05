# booking/admin.py
from django.contrib import admin
from .models import Room, Booking


admin.site.register(Booking)
@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ['number', 'room_type', 'price', 'is_available']
    list_filter = ['room_type', 'is_available']