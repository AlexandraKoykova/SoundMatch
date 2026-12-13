from django.test import TestCase
from django.urls import reverse
from .models import AppUser


class AccountTests(TestCase):
    def test_home(self):
        self.assertTemplateUsed(self.client.get(reverse('home')), 'home.html')

    def test_registration(self):
        response = self.client.post(reverse('accounts:register'), {
            'role': 'Clients', 'username': 'newclient', 'email': 'client@example.com', 'city': 'Sofia',
            'password1': 'UniquePass!893', 'password2': 'UniquePass!893',
        })
        self.assertRedirects(response, reverse('accounts:login'))
        self.assertTrue(AppUser.objects.get(username='newclient').check_password('UniquePass!893'))

    def test_private_bookings(self):
        self.assertRedirects(self.client.get(reverse('bookings:booking_list')),
                             reverse('accounts:login') + '?next=' + reverse('bookings:booking_list'))

    def test_logout(self):
        user = AppUser.objects.create_user(username='client', password='UniquePass!893')
        self.client.force_login(user)
        self.assertRedirects(self.client.post(reverse('accounts:logout')), reverse('home'))
        self.assertNotIn('_auth_user_id', self.client.session)
