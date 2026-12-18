
from django.contrib import admin
from django.urls import path, include
from django.views.generic import TemplateView
from django.conf import settings
from .views import ArtistImageView

urlpatterns = [
    path(
        '',
        TemplateView.as_view(template_name='home.html'),
        name='home'
    ),
    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('artists/', include('artists.urls')),
    path('api/', include('artists.api_urls')),
    path('bookings/', include('bookings.urls')),
    path('genres/', include('genres.urls')),
    path('reviews/', include('reviews.urls')),
]

# Artist images are available both locally and with DEBUG=False.
urlpatterns += [
    path('media/artists/<str:filename>', ArtistImageView.as_view(), name='artist_image'),
]
