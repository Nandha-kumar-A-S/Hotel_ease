from django.db import models
from django.contrib.auth.models import User
from django.dispatch import receiver
from django.db.models.signals import post_save
from django.core.exceptions import ValidationError
from django.db.models import Q
from django.utils import timezone



class Room(models.Model):
    ROOM_TYPE_CHOICES = [
        ('single', 'Single'),
        ('double', 'Double'),
        ('suite', 'Suite'),
    ]

    name = models.CharField(max_length=100, default='Room Name')
    number = models.CharField(max_length=10)
    room_type = models.CharField(max_length=10, choices=ROOM_TYPE_CHOICES)
    price = models.DecimalField(max_digits=8, decimal_places=2, default=1000.00)
    description = models.TextField()
    # is_available = models.BooleanField(default=True)
    image = models.ImageField(upload_to='room_images/', blank=True, null=True)

    @property
    def is_available(self):
        today = timezone.now().date()
        return not self.booking_set.filter(
            check_out__gte=today,
            check_in__lte=today
        ).exists()


    def __str__(self):
        return f"Room {self.number} ({self.get_room_type_display()})"


class Booking(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    room = models.ForeignKey(Room, on_delete=models.CASCADE)
    check_in = models.DateField()
    check_out = models.DateField()
    booked_on = models.DateTimeField(auto_now_add=True)

    def clean(self):
    # Don't run validation if any required field is missing
        if not all([self.room_id, self.check_in, self.check_out]):
            return

        # Prevent overlapping bookings
        if Booking.objects.filter(
            room=self.room,
            check_in__lt=self.check_out,
            check_out__gt=self.check_in
        ).exclude(pk=self.pk).exists():
            raise ValidationError("This room is already booked for the selected dates.")


    def __str__(self):
            return f"Booking by {self.user.username} for Room {self.room.number}"


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    bio = models.TextField(blank=True)
    phone = models.CharField(max_length=15, blank=True)
    profile_image = models.ImageField(upload_to='profile_images/', blank=True)

    def __str__(self):
        return f"{self.user.username} Profile"


@receiver(post_save, sender=User)
def create_or_update_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)
    else:
        instance.profile.save()

@property
def is_available(self):
    today = timezone.now().date()
    return not self.bookings.filter(check_out__gte=today, check_in__lte=today).exists()

