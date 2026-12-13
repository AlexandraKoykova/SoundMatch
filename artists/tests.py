from datetime import timedelta
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from accounts.models import AppUser
from bookings.models import Booking
from .models import Artist


class ArtistDeletionTests(TestCase):
    def test_protected_artist(self):
        user = AppUser.objects.create_user(username='tester')
        from django.contrib.auth.models import Group
        user.groups.add(Group.objects.get(name='Artists'))
        self.client.force_login(user)
        artist = Artist.objects.create(owner=user, stage_name='Test Artist', bio='Bio', city='Sofia', booking_price=100)
        Booking.objects.create(artist=artist, client_name='Client', client_email='client@example.com',
                               client_phone='123456', event_date=timezone.localdate()+timedelta(days=1),
                               event_location='Sofia', event_type='wedding')
        response = self.client.post(reverse('artists:artist_delete', args=[artist.pk]), follow=True)
        self.assertContains(response, 'This artist cannot be deleted while bookings exist.')
        self.assertTrue(Artist.objects.filter(pk=artist.pk).exists())
