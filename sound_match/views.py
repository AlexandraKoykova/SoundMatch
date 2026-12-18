from pathlib import Path

from django.core.files.storage import default_storage
from django.http import FileResponse, Http404
from django.views import View

from artists.models import Artist


class ArtistImageView(View):
    """Serve only referenced public artist images; never arbitrary uploaded files."""

    content_types = {
        '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.png': 'image/png',
        '.gif': 'image/gif', '.webp': 'image/webp',
    }

    def get(self, request, filename):
        content_type = self.content_types.get(Path(filename).suffix.lower())
        if not content_type or '/' in filename or '\\' in filename:
            raise Http404
        name = f'artists/{filename}'
        if not Artist.objects.filter(profile_image=name).exists():
            raise Http404
        try:
            response = FileResponse(default_storage.open(name, 'rb'), content_type=content_type)
        except FileNotFoundError:
            raise Http404
        response['X-Content-Type-Options'] = 'nosniff'
        response['Cache-Control'] = 'public, max-age=3600'
        return response
