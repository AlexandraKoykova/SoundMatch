"""Background email jobs. The web request only creates a persistent queue entry."""

import logging
from datetime import timedelta

from django.conf import settings
from django.core.mail import EmailMessage
from django.db.models import F, Q
from django.utils import timezone

from .models import BookingNotification

logger = logging.getLogger(__name__)
MAX_ATTEMPTS = 3
LEASE_TIME = timedelta(minutes=5)


def process_next_notification():
    """Claim and process one ready job; return its result or None if idle."""
    now = timezone.now()
    status = BookingNotification.Status
    abandoned = Q(status=status.PROCESSING, claimed_at__lt=now - LEASE_TIME)
    ready = Q(status=status.PENDING, available_at__lte=now) | abandoned

    # Recover expired claims, but never retry indefinitely.
    BookingNotification.objects.filter(
        abandoned, attempts__gte=MAX_ATTEMPTS
    ).update(status=status.FAILED, claimed_at=None)

    job_id = BookingNotification.objects.filter(
        ready, attempts__lt=MAX_ATTEMPTS
    ).values_list('pk', flat=True).first()
    if job_id is None:
        return None

    # Conditional update: two polling workers cannot claim the same ready row.
    claimed = BookingNotification.objects.filter(
        ready, pk=job_id, attempts__lt=MAX_ATTEMPTS
    ).update(
        status=status.PROCESSING, claimed_at=now, attempts=F('attempts') + 1
    )
    if not claimed:
        return None

    job = BookingNotification.objects.select_related('booking__artist').filter(
        pk=job_id
    ).first()
    if job is None:  # The booking was deleted before the worker could send.
        return None

    active_claim = BookingNotification.objects.filter(
        pk=job_id, status=status.PROCESSING, claimed_at=now
    )
    try:
        booking = job.booking
        email = EmailMessage(
            subject='SoundMatch: Booking request received',
            body=(
                f'Your request for {booking.artist.stage_name} on '
                f'{booking.event_date:%d %b %Y} has been received.\n\n'
                'You can check the current status in your SoundMatch account.'
            ),
            to=[booking.client_email],
        )
        if email.send() != 1:
            raise RuntimeError('Email was not accepted by the configured mailer.')
    except Exception as exc:
        # Keep contact information and mail credentials out of worker logs.
        logger.warning('Booking notification %s failed (%s)', job_id, type(exc).__name__)
        next_status = status.FAILED if job.attempts >= MAX_ATTEMPTS else status.PENDING
        active_claim.update(
            status=next_status, claimed_at=None,
            available_at=timezone.now() + timedelta(seconds=30 * job.attempts),
        )
        return next_status

    backend = settings.MAILERS['default']['BACKEND']
    simulated = backend in {
        'django.core.mail.backends.console.EmailBackend',
        'bookings.mailers.DemoEmailBackend',
    }
    result = status.SIMULATED if simulated else status.SENT
    active_claim.update(status=result, claimed_at=None,
                        sent_at=None if simulated else timezone.now())
    return result
