import re

from django import forms
from django.db.models import Q
from artists.models import Artist
from django.utils import timezone

from .models import Booking


class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = [
            'artist',
            'client_name',
            'client_email',
            'client_phone',
            'event_date',
            'event_location',
            'event_type',
            'message',
        ]
        labels = {
            'artist': 'Choose Artist',
            'client_name': 'Your Name',
            'client_email': 'Email Address',
            'client_phone': 'Phone Number',
            'event_date': 'Event Date',
            'event_location': 'Event Location',
            'event_type': 'Event Type',
            'message': 'Additional Information',
        }
        widgets = {
            'client_name': forms.TextInput(attrs={
                'placeholder': 'Enter your full name',
            }),
            'client_email': forms.EmailInput(attrs={
                'placeholder': 'example@email.com',
            }),
            'client_phone': forms.TextInput(attrs={
                'placeholder': '+359...',
            }),
            'event_date': forms.DateInput(attrs={
             'type': 'date',
             'class': 'date-input',
             },
             format='%Y-%m-%d',
            ),
            'event_location': forms.TextInput(attrs={
                'placeholder': 'e.g. Sofia',
            }),
            'message': forms.Textarea(attrs={
                'placeholder': 'Tell us about your event',
                'rows': 4,
            }),
        }
        help_texts = {
            'event_date': 'Choose a future date.',
            'message': 'Optional details about your event.',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['artist'].queryset = Artist.objects.filter(
            Q(is_available=True) | Q(pk=self.instance.artist_id)
        ).order_by('stage_name')

    def clean_client_phone(self):
        phone = self.cleaned_data['client_phone']
        if not re.fullmatch(r'[+0-9 ()-]+', phone) or not 6 <= sum(c.isdigit() for c in phone) <= 15:
            raise forms.ValidationError('Enter a valid phone number with 6–15 digits.')
        return phone

    def clean_event_date(self):
        event_date = self.cleaned_data['event_date']

        if event_date < timezone.localdate():
            raise forms.ValidationError(
                'The event date cannot be in the past.'
            )

        return event_date

class BookingUpdateForm(BookingForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["artist"].disabled = True

class BookingStatusForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ['artist', 'status']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['artist'].disabled = True

