"""Populate a fresh SoundMatch database without replacing existing profiles."""
import json
from pathlib import Path

from django.conf import settings
from django.core.files import File
from django.core.files.storage import default_storage
from django.core.management.base import BaseCommand
from django.db import transaction

from artists.models import Artist
from genres.models import Genre


class Command(BaseCommand):
    help = 'Add example genres and artists from the supplied fixtures (no overwrites).'

    @transaction.atomic
    def handle(self, *args, **options):
        genres = {}
        for record in json.loads((settings.BASE_DIR / 'genres.json').read_text(encoding='utf-8')):
            fields = record['fields']
            genre, _ = Genre.objects.get_or_create(
                name=fields['name'], defaults={'description': fields['description']}
            )
            if not genre.description and fields.get('description'):
                genre.description = fields['description']
                genre.save(update_fields=['description'])
            genres[record['pk']] = genre

        created_count = 0
        for record in json.loads((settings.BASE_DIR / 'artists.json').read_text(encoding='utf-8')):
            fields = record['fields'].copy()
            genre_ids = fields.pop('genres')
            fields.pop('created_at', None)
            name = fields.pop('stage_name')
            image = fields.pop('profile_image', '')
            artist, created = Artist.objects.get_or_create(stage_name=name, defaults=fields)
            if created:
                artist.genres.set([genres[pk] for pk in genre_ids])
                if image:
                    source = settings.BASE_DIR / 'media' / Path(image)
                    if source.is_file() and not default_storage.exists(image):
                        with source.open('rb') as binary:
                            image = default_storage.save(image, File(binary))
                    if default_storage.exists(image):
                        artist.profile_image = image
                        artist.save(update_fields=['profile_image'])
                created_count += 1
            elif image and artist.profile_image.name == image and not default_storage.exists(image):
                # Restore bundled demo images after a restart on a new filesystem.
                source = settings.BASE_DIR / 'media' / Path(image)
                if source.is_file():
                    with source.open('rb') as binary:
                        default_storage.save(image, File(binary))
        self.stdout.write(self.style.SUCCESS(f'Demo catalog ready; {created_count} new artist(s).'))
