from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.db.models import Q
from django.core.mail import send_mail
from django.conf import settings
from django.core.exceptions import ValidationError
from django.contrib import messages
from django.urls import reverse
from django.contrib.auth import logout
from django.contrib.auth import authenticate, login
from datetime import date


from .forms import (
    RoomForm, BookingForm, SearchForm,
    UserForm, ProfileForm, ProfileUpdateForm
)
from .models import Room, Booking, Profile


def home(request):
    form = SearchForm(request.GET or None)
    rooms = Room.objects.all()

    if form.is_valid():
        check_in = form.cleaned_data['check_in']
        check_out = form.cleaned_data['check_out']
        room_type = form.cleaned_data['room_type']
        min_price = form.cleaned_data['min_price']
        max_price = form.cleaned_data['max_price']

        # Filter out rooms already booked for selected dates
        conflicting_bookings = Booking.objects.filter(
            Q(check_in__lt=check_out) & Q(check_out__gt=check_in)
        ).values_list('room_id', flat=True)

        rooms = rooms.exclude(id__in=conflicting_bookings)

        if room_type:
            rooms = rooms.filter(room_type=room_type)
        if min_price is not None:
            rooms = rooms.filter(price__gte=min_price)
        if max_price is not None:
            rooms = rooms.filter(price__lte=max_price)

    return render(request, 'booking/home.html', {
        'rooms': rooms,
        'form': form
    })


@login_required
def book_room(request, room_id):
    room = get_object_or_404(Room, id=room_id)
    if request.method == 'POST':
        form = BookingForm(request.POST)
        if form.is_valid():
            booking = form.save(commit=False)
            booking.room = room           # ✅ Associate room
            booking.user = request.user   # ✅ Associate user if needed
            booking.save()
            return redirect('my_bookings')
    else:
        form = BookingForm()
    return render(request, 'booking/book_room.html', {'form': form, 'room': room})



@login_required
def my_bookings(request):
    bookings = Booking.objects.filter(user=request.user)
    return render(request, 'booking/my_bookings.html', {
        'bookings': bookings
    })

@login_required
def booking_details(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)
    return render(request, 'booking/booking_details.html', {
        'booking': booking
    })


def signup(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('home.html')
    else:
        form = UserCreationForm()
    return render(request, 'registration/signup.html', {'form': form})


@login_required
def profile(request):
    bookings = Booking.objects.filter(user=request.user)
    return render(request, 'booking/profile.html', {
        'user': request.user,
        'bookings': bookings
    })


@login_required
def edit_profile(request):
    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            return redirect('profile')
    else:
        form = ProfileUpdateForm(instance=request.user)

    return render(request, 'booking/edit_profile.html', {'form': form})


def room_list(request):
    rooms = Room.objects.all()
    return render(request, 'booking/room_list.html', {'rooms': rooms})


@login_required
def add_room(request):
    if request.method == 'POST':
        form = RoomForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('room_list')
    else:
        form = RoomForm()
    return render(request, 'booking/add_room.html', {'form': form})


@login_required
def profile_view(request):
    return render(request, 'booking/profile.html', {'user': request.user})


def logout_view(request):
    logout(request)
    return render(request, 'registration/logout.html')  # or redirect to login if preferred

def welcome_page(request):
    return render(request, 'booking/home.html')  # Make sure welcome.html exists in templates

def available_rooms(request):
    today = date.today()
    all_rooms = Room.objects.all()
    available_rooms = []

    for room in all_rooms:
        # Check if this room has any active booking
        is_booked = Booking.objects.filter(
            room=room,
            check_out__gte=today,
            check_in__lte=today
        ).exists()

        room.is_available = not is_booked
        available_rooms.append(room)

    return render(request, 'available_rooms.html', {'rooms': available_rooms})

@login_required
def cancel_booking(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)
    room = booking.room
    room.is_available = True
    room.save()
    booking.delete()
    messages.success(request, "Your booking has been cancelled.")
    return redirect('home')  # or wherever you want to redirect after cancellation
