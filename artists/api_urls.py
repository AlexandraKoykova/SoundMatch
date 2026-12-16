from django.urls import path

from .api_views import (
    ArtistDetailAPIView, ArtistListAPIView, FavoriteArtistsAPIView,
)

app_name = 'artists_api'

urlpatterns = [
    path('artists/', ArtistListAPIView.as_view(), name='artist-list'),
    path('artists/<int:pk>/', ArtistDetailAPIView.as_view(), name='artist-detail'),
    path('favorites/', FavoriteArtistsAPIView.as_view(), name='favorites'),
]
