from django.conf import settings
from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone


class Booking(models.Model):
    client = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="owned_bookings")

    class StatusChoices(models.TextChoices):
        PENDING = 'pending', 'Pending'
        CONFIRMED = 'confirmed', 'Confirmed'
        REJECTED = 'rejected', 'Rejected'

    class EventTypeChoices(models.TextChoices):
        WEDDING = 'wedding', 'Wedding'
        CLUB = 'club', 'Club'
        PRIVATE_PARTY = 'private_party', 'Private Party'
        CORPORATE = 'corporate', 'Corporate Event'
        OTHER = 'other', 'Other'

    artist = models.ForeignKey(
        'artists.Artist',
        on_delete=models.PROTECT,
        related_name='bookings',
    )
    client_name = models.CharField(
        max_length=100,
    )
    client_email = models.EmailField()
    client_phone = models.CharField(
        max_length=20,
    )
    event_date = models.DateField()
    event_location = models.CharField(
        max_length=150,
    )
    event_type = models.CharField(
        max_length=20,
        choices=EventTypeChoices.choices,
    )
    message = models.TextField(
        blank=True,
    )
    status = models.CharField(
        max_length=20,
        choices=StatusChoices.choices,
        default=StatusChoices.PENDING,
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['artist', 'event_date'],
                condition=models.Q(status='confirmed'),
                name='unique_confirmed_artist_event_date',
            ),
        ]

    def clean(self):
        super().clean()

        if self.event_date and self.event_date < timezone.localdate():
            raise ValidationError('The event date cannot be in the past.')

        if self._state.adding and self.artist_id and not self.artist.is_available:
            raise ValidationError('This artist is currently unavailable for bookings.')

        if (
                self.artist_id
                and self.event_date
                and self.status == self.StatusChoices.CONFIRMED
        ):
            conflicting_bookings = Booking.objects.filter(
                artist_id=self.artist_id,
                event_date=self.event_date,
                status=self.StatusChoices.CONFIRMED,
            ).exclude(pk=self.pk)

            if conflicting_bookings.exists():
                raise ValidationError('This artist is already booked for this date.')

    def __str__(self):
        return f'{self.artist} - {self.event_date} ({self.status})'


from django.conf import settings
from django.db import models

# Create your models here.


class BookingNotification(models.Model):
    """Persistent queue for booking acknowledgment emails."""

    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending'
        PROCESSING = 'processing', 'Processing'
        SENT = 'sent', 'Sent'
        SIMULATED = 'simulated', 'Simulated (demo)'
        FAILED = 'failed', 'Failed'

    booking = models.OneToOneField(
        Booking, on_delete=models.CASCADE, related_name='notification'
    )
    status = models.CharField(max_length=12, choices=Status.choices,
                              default=Status.PENDING)
    attempts = models.PositiveSmallIntegerField(default=0)
    available_at = models.DateTimeField(default=timezone.now)
    claimed_at = models.DateTimeField(null=True, blank=True)
    sent_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['available_at', 'pk']
        indexes = [models.Index(fields=['status', 'available_at'])]

    def __str__(self):
        return f'Booking #{self.booking_id}: {self.get_status_display()}'
