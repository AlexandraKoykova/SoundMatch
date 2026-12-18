from datetime import timedelta

from django.contrib.auth.models import Group
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import AppUser
from artists.models import Artist
from bookings.forms import BookingForm, BookingUpdateForm, BookingStatusForm
from bookings.models import Booking


class BookingSecurityTests(TestCase):
    def setUp(self):
        self.owner = AppUser.objects.create_user(username='owner')
        self.owner.groups.add(Group.objects.get(name='Artists'))
        self.customer = AppUser.objects.create_user(username='customer')
        self.customer.groups.add(Group.objects.get(name='Clients'))
        self.other = AppUser.objects.create_user(username='other')
        self.other.groups.add(Group.objects.get(name='Clients'))
        self.artist = Artist.objects.create(owner=self.owner, stage_name='Singer',
                                           bio='Bio', city='Sofia', booking_price=100)
        self.data = {'artist': self.artist.pk, 'client_name': 'Customer',
                     'client_email': 'customer@example.com', 'client_phone': '+359888888888',
                     'event_date': (timezone.localdate() + timedelta(days=10)).isoformat(),
                     'event_location': 'Sofia', 'event_type': 'wedding', 'message': ''}
        self.booking = Booking.objects.create(client=self.customer, **{
            **self.data, 'artist': self.artist
        })

    def test_booking_private(self):
        url = reverse('bookings:booking_detail', args=[self.booking.pk])
        self.assertEqual(self.client.get(url).status_code, 302)
        self.client.force_login(self.other)
        self.assertEqual(self.client.get(url).status_code, 404)
        self.client.force_login(self.owner)
        self.assertEqual(self.client.get(url).status_code, 200)

    def test_other_client_cannot_update_or_delete(self):
        self.client.force_login(self.other)
        for action in ('booking_edit', 'booking_delete'):
            url = reverse(f'bookings:{action}', args=[self.booking.pk])
            self.assertEqual(self.client.post(url, self.data).status_code, 404)

    def test_booking_requires_available_artist(self):
        self.artist.is_available = False
        self.artist.save()
        self.assertFalse(BookingForm(data=self.data).is_valid())

    def test_invalid_phone_rejected(self):
        form = BookingForm(data={**self.data, 'client_phone': 'not a phone'})
        self.assertFalse(form.is_valid())
        self.assertIn('client_phone', form.errors)

    def test_disabled_artist_ignores_tampered_id(self):
        other = Artist.objects.create(stage_name='Other singer', bio='Bio',
                                      city='Sofia', booking_price=100)
        form = BookingUpdateForm(data={**self.data, 'artist': other.pk}, instance=self.booking)
        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.save().artist_id, self.artist.pk)

    def test_artist_cannot_confirm_conflicting_booking(self):
        Booking.objects.filter(pk=self.booking.pk).update(status='confirmed')
        second = Booking.objects.create(client=self.other, **{**self.data, 'artist': self.artist})
        second.refresh_from_db()
        form = BookingStatusForm(data={'artist': self.artist.pk, 'status': 'confirmed'}, instance=second)
        self.assertFalse(form.is_valid())
        self.assertIn('already booked', str(form.errors))

    def test_database_enforces_unique_confirmed_booking(self):
        Booking.objects.filter(pk=self.booking.pk).update(status='confirmed')
        with self.assertRaises(IntegrityError), transaction.atomic():
            Booking.objects.create(client=self.other, status='confirmed',
                                   **{**self.data, 'artist': self.artist})

    def test_artist_is_preselected(self):
        self.client.force_login(self.customer)
        response = self.client.get(reverse('bookings:booking_add'), {'artist': self.artist.pk})
        self.assertEqual(response.context['form'].initial['artist'], self.artist.pk)
