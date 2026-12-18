from datetime import timedelta
from unittest.mock import patch

from django.contrib.auth.models import Group
from django.core import mail
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from accounts.models import AppUser
from artists.models import Artist
from .models import Booking, BookingNotification
from .tasks import process_next_notification


@override_settings(MAILERS={
    'default': {'BACKEND': 'django.core.mail.backends.locmem.EmailBackend'}
})
class BookingNotificationTests(TestCase):
    def setUp(self):
        self.client_user = AppUser.objects.create_user(username='booking_client')
        self.client_user.groups.add(Group.objects.get(name='Clients'))
        self.artist = Artist.objects.create(
            stage_name='Notification Artist', bio='Singer', city='Sofia',
            booking_price=100,
        )
        self.data = {
            'artist': self.artist.pk, 'client_name': 'Test Client',
            'client_email': 'client@example.com', 'client_phone': '+3591234567',
            'event_date': (timezone.localdate() + timedelta(days=3)).isoformat(),
            'event_location': 'Sofia', 'event_type': 'wedding', 'message': '',
        }

    def queue_booking(self):
        self.client.force_login(self.client_user)
        response = self.client.post(reverse('bookings:booking_add'), self.data)
        self.assertRedirects(response, reverse('bookings:booking_list'))
        return BookingNotification.objects.get()

    def test_booking_queues_notification_without_sending_in_request(self):
        job = self.queue_booking()
        self.assertEqual(job.status, BookingNotification.Status.PENDING)
        self.assertEqual(job.booking.client, self.client_user)
        self.assertEqual(len(mail.outbox), 0)

    def test_worker_sends_once_and_records_completion(self):
        job = self.queue_booking()
        call_command('process_booking_notifications', '--once')
        job.refresh_from_db()
        self.assertEqual(job.status, BookingNotification.Status.SENT)
        self.assertEqual(job.attempts, 1)
        self.assertIsNotNone(job.sent_at)
        self.assertEqual(mail.outbox[0].to, ['client@example.com'])
        self.assertIn('Notification Artist', mail.outbox[0].body)
        self.assertIsNone(process_next_notification())
        self.assertEqual(len(mail.outbox), 1)

    def test_failure_is_scheduled_for_retry(self):
        job = self.queue_booking()
        with patch('bookings.tasks.EmailMessage.send', side_effect=OSError('Unavailable')):
            self.assertEqual(process_next_notification(), BookingNotification.Status.PENDING)
        job.refresh_from_db()
        self.assertEqual(job.attempts, 1)
        self.assertGreater(job.available_at, timezone.now())
        self.assertIsNone(process_next_notification())

    def test_invalid_booking_does_not_queue_email(self):
        self.client.force_login(self.client_user)
        data = {**self.data, 'event_date': '2000-01-01'}
        response = self.client.post(reverse('bookings:booking_add'), data)
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Booking.objects.exists())
        self.assertFalse(BookingNotification.objects.exists())

    @override_settings(MAILERS={'default': {'BACKEND': 'bookings.mailers.DemoEmailBackend'}})
    def test_demo_worker_marks_simulated_not_sent(self):
        job = self.queue_booking()
        self.assertEqual(process_next_notification(), BookingNotification.Status.SIMULATED)
        job.refresh_from_db()
        self.assertIsNone(job.sent_at)


class ResendTransportTests(TestCase):
    @override_settings(
        MAILERS={'default': {'BACKEND': 'bookings.mailers.ResendEmailBackend',
                             'OPTIONS': {'api_key': 'test'}}},
        DEFAULT_FROM_EMAIL='sender@example.com',
    )
    @patch('bookings.mailers.urlopen')
    def test_https_transport(self, urlopen):
        import json
        from django.core.mail import EmailMessage
        urlopen.return_value.__enter__.return_value.status = 200
        self.assertEqual(EmailMessage('Subject', 'Body', to=['client@example.com']).send(), 1)
        request = urlopen.call_args.args[0]
        self.assertEqual(request.full_url, 'https://api.resend.com/emails')
        self.assertEqual(request.get_header('Authorization'), 'Bearer test')
        self.assertEqual(json.loads(request.data)['to'], ['client@example.com'])
