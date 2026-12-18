from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient

from accounts.models import AppUser
from genres.models import Genre
from .models import Artist


class ArtistAPITests(TestCase):
    def setUp(self):
        self.api = APIClient()
        self.owner = AppUser.objects.create_user(username='artist_owner')
        self.client_user = AppUser.objects.create_user(username='api_client')
        self.client_user.groups.add(Group.objects.get(name='Clients'))
        self.other = AppUser.objects.create_user(username='other_client')
        self.other.groups.add(Group.objects.get(name='Clients'))
        self.artist = Artist.objects.create(
            owner=self.owner, stage_name='API Artist', real_name='Private Name',
            bio='Singer', city='Sofia', booking_price=100, is_available=True,
        )
        self.unavailable = Artist.objects.create(
            stage_name='Unavailable Artist', bio='Singer', city='Plovdiv',
            booking_price=200, is_available=False,
        )
        self.artist.genres.add(Genre.objects.get_or_create(name='Pop')[0])
        self.artist.favorited_by.add(self.client_user)

    def test_public_list_returns_paginated_safe_fields(self):
        response = self.api.get(reverse('artists_api:artist-list'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['count'], 2)
        item = response.data['results'][0]
        self.assertEqual(item['stage_name'], self.artist.stage_name)
        self.assertEqual(item['genres'], ['Pop'])
        self.assertNotIn('owner', item)
        self.assertNotIn('real_name', item)
        self.assertNotIn('favorited_by', item)

    def test_public_list_filters_availability(self):
        response = self.api.get(reverse('artists_api:artist-list'), {'available':'true'})
        self.assertEqual(response.data['count'], 1)
        self.assertEqual(response.data['results'][0]['id'], self.artist.pk)

    def test_search_and_order(self):
        response = self.api.get(reverse('artists_api:artist-list'), {'search':'Pop'})
        self.assertEqual(response.data['count'], 1)
        response = self.api.get(reverse('artists_api:artist-list'), {'ordering':'-booking_price'})
        self.assertEqual(response.data['results'][0]['id'], self.unavailable.pk)

    def test_public_detail_is_read_only(self):
        url = reverse('artists_api:artist-detail', args=[self.artist.pk])
        self.assertEqual(self.api.get(url).status_code, 200)
        self.api.force_authenticate(user=self.owner)
        self.assertEqual(self.api.patch(url, {'city':'Other'}).status_code, 405)
        self.artist.refresh_from_db()
        self.assertEqual(self.artist.city, 'Sofia')

    def test_missing_artist_returns_404(self):
        self.assertEqual(self.api.get(reverse('artists_api:artist-detail', args=[99999])).status_code, 404)

    def test_favorites_require_login_and_return_only_own_artists(self):
        url = reverse('artists_api:favorites')
        self.assertIn(self.api.get(url).status_code, (401, 403))
        self.api.force_authenticate(user=self.client_user)
        self.assertEqual(self.api.get(url).data['count'], 1)
        self.api.force_authenticate(user=self.other)
        self.assertEqual(self.api.get(url).data['count'], 0)
