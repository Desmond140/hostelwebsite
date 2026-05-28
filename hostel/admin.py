from django.contrib import admin
from .models import Student, Room, Amenity, Booking, ContactInquiry

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('email', 'first_name', 'last_name', 'admission_number')

@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ('room_number', 'price', 'is_available')

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('student', 'room', 'status', 'is_paid')
    list_filter = ('status', 'is_paid')

admin.site.register(Amenity)
admin.site.register(ContactInquiry)