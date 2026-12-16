from time import sleep

from django.core.management.base import BaseCommand, CommandError
from django.db import close_old_connections

from bookings.tasks import process_next_notification


class Command(BaseCommand):
    help = 'Process booking email jobs in a separate background worker.'

    def add_arguments(self, parser):
        parser.add_argument('--once', action='store_true',
                            help='Drain ready jobs and exit.')
        parser.add_argument('--interval', type=float, default=2.0,
                            help='Seconds between polls when the queue is empty.')

    def handle(self, *args, **options):
        interval = options['interval']
        if interval <= 0:
            raise CommandError('Poll interval must be greater than zero.')
        self.stdout.write('SoundMatch notification worker started.')
        try:
            while True:
                close_old_connections()
                result = process_next_notification()
                if result is not None:
                    self.stdout.write(f'Notification result: {result}')
                    continue
                if options['once']:
                    break
                sleep(interval)
        except KeyboardInterrupt:
            self.stdout.write('Worker stopped.')
        finally:
            close_old_connections()
