from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse
from accounts.models import AppUser
from artists.models import Artist
from .models import Review


class ReviewOwnershipTests(TestCase):
    def setUp(self):
        self.author = AppUser.objects.create_user(username='author')
        self.other = AppUser.objects.create_user(username='other')
        group = Group.objects.get(name='Clients')
        self.author.groups.add(group)
        self.other.groups.add(group)
        self.artist = Artist.objects.create(stage_name='Test Artist', bio='Bio', city='Sofia', booking_price=100)
        self.review = Review.objects.create(author=self.author, artist=self.artist, reviewer_name='Author', rating=4, comment='Great performance')

    def test_owner_can_edit(self):
        self.client.force_login(self.author)
        response = self.client.post(reverse('reviews:review_edit', args=[self.review.pk]), {'artist': self.artist.pk, 'reviewer_name': 'Author', 'rating': 5, 'comment': 'Excellent performance'})
        self.assertEqual(response.status_code, 302)
        self.review.refresh_from_db()
        self.assertEqual(self.review.rating, 5)

    def test_owner_can_delete(self):
        self.client.force_login(self.author)
        self.client.post(reverse('reviews:review_delete', args=[self.review.pk]))
        self.assertFalse(Review.objects.filter(pk=self.review.pk).exists())

    def test_other_client_cannot_modify_review(self):
        self.client.force_login(self.other)
        for name in ('review_edit', 'review_delete'):
            self.assertEqual(self.client.post(reverse('reviews:' + name, args=[self.review.pk])).status_code, 404)
        self.assertTrue(Review.objects.filter(pk=self.review.pk).exists())
