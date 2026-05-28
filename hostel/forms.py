from django import forms
from .models import Booking, Room, ContactInquiry, Student


class BookingForm(forms.ModelForm):
    duration_months = forms.ChoiceField(choices=[(i, f"{i}Months") for i in range(1, 13)])
    class Meta:
        model = Booking
        fields = ['room','duration_months',]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Only show rooms that are actually available
        self.fields['room'].queryset = Room.objects.filter(is_available=True)


class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactInquiry
        fields = ['full_name', 'email', 'subject', 'message']

class StudentUpdateForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ['first_name', 'last_name', 'phone', 'course', 'gender', 'profile_picture']

