from django.contrib.auth.models import Group
from django.test import TestCase, override_settings
from django.urls import reverse
from django.views.defaults import server_error

from accounts.models import AppUser


class SiteTests(TestCase):
    def test_home_and_navigation(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, reverse('home'))
        self.assertContains(response, 'SoundMatch')
        self.assertNotContains(response, 'href="/api/artists/"')

    def test_invalid_genre_filter_is_safe(self):
        for value in ('abc', '999999999999999999999999999999999999'):
            response = self.client.get(reverse('artists:artist_list'), {'genre': value})
            self.assertEqual(response.status_code, 200)

    def test_profile_requires_login(self):
        url = reverse('accounts:profile')
        self.assertEqual(self.client.get(url).status_code, 302)
        user = AppUser.objects.create_user(username='profile_user', city='Sofia')
        user.groups.add(Group.objects.get(name='Clients'))
        self.client.force_login(user)
        self.assertContains(self.client.get(url), 'profile_user')

    @override_settings(DEBUG=False)
    def test_custom_404(self):
        self.assertContains(self.client.get('/missing-page/'), 'missed the stage', status_code=404)

    @override_settings(DEBUG=False)
    def test_custom_403(self):
        user = AppUser.objects.create_user(username='no_permissions')
        self.client.force_login(user)
        self.assertContains(self.client.get(reverse('bookings:booking_add')), 'Access denied', status_code=403)

    def test_custom_500(self):
        from django.test import RequestFactory
        response = server_error(RequestFactory().get('/'))
        self.assertContains(response, 'Something went wrong', status_code=500)

    def test_booking_profile_is_private(self):
        from django.test import Client
        from django.contrib.auth.models import Group
        user = AppUser.objects.create_user(username='private_account', email='private@example.com')
        user.groups.add(Group.objects.get(name='Clients'))
        self.client.force_login(user)
        self.assertContains(self.client.get(reverse('accounts:profile')), 'private@example.com')
        self.assertNotContains(Client().get('/'), 'private@example.com')

    def test_artist_picture_access(self):
        from django.conf import settings
        from artists.models import Artist
        picture = next((settings.BASE_DIR / 'media' / 'artists').glob('*.jpg'))
        artist = Artist.objects.create(stage_name='Photo artist', bio='Bio',
                                       city='Sofia', booking_price=100,
                                       profile_image=f'artists/{picture.name}')
        response = self.client.get(artist.profile_image.url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'image/jpeg')
        response.close()
        self.assertEqual(self.client.get('/media/artists/not-an-image.html').status_code, 404)
