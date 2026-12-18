"""Small mail transports for deployment on hosts without outbound SMTP."""
import json
import logging
from urllib.request import Request, urlopen

from django.core.mail.backends.base import BaseEmailBackend

logger = logging.getLogger(__name__)


class DemoEmailBackend(BaseEmailBackend):
    """Simulate sending in a public demo without logging personal information."""

    def send_messages(self, email_messages):
        count = len(email_messages or [])
        logger.info('Simulated %s booking notification(s); no external email was sent.', count)
        return count


class ResendEmailBackend(BaseEmailBackend):
    """Send SoundMatch plain-text booking acknowledgements over HTTPS."""

    def __init__(self, *, api_key, **kwargs):
        super().__init__(**kwargs)
        self.api_key = api_key

    def send_messages(self, email_messages):
        sent = 0
        for message in email_messages or []:
            if not message.to:
                continue
            payload = json.dumps({
                'from': message.from_email,
                'to': message.to,
                'subject': message.subject,
                'text': message.body,
            }).encode('utf-8')
            request = Request(
                'https://api.resend.com/emails',
                data=payload,
                headers={'Authorization': f'Bearer {self.api_key}',
                         'Content-Type': 'application/json',
                         'User-Agent': 'SoundMatch/1.0'},
                method='POST',
            )
            with urlopen(request, timeout=20) as response:
                if not 200 <= response.status < 300:
                    raise RuntimeError('Email service rejected the message.')
            sent += 1
        return sent
