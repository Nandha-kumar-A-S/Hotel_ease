# booking/forms.py
from django import forms
from .models import Booking,Room,Profile
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserChangeForm

class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ['check_in', 'check_out']
        widgets = {
            'check_in': forms.DateInput(attrs={'type': 'date'}),
            'check_out': forms.DateInput(attrs={'type': 'date'}),
        }
class SearchForm(forms.Form):
    check_in = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}))
    check_out = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}))
    room_type = forms.ChoiceField(choices=[('', 'All Types')] + Room.ROOM_TYPE_CHOICES, required=False)
    min_price = forms.DecimalField(required=False, min_value=0, label='Min ₹')
    max_price = forms.DecimalField(required=False, min_value=0, label='Max ₹')

class RoomForm(forms.ModelForm):
    class Meta:
        model = Room
        fields = '__all__'

class UserForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email']

class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['bio', 'phone', 'profile_image']

class ProfileUpdateForm(UserChangeForm):
    password = None  # Hide the password field

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email']

