from rest_framework import generics
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import AllowAny, BasePermission, IsAuthenticated

from .models import Artist
from .serializers import ArtistSerializer


class ArtistPagination(PageNumberPagination):
    page_size = 20


class ArtistAPIBase:
    serializer_class = ArtistSerializer
    queryset = Artist.objects.prefetch_related('genres').order_by('stage_name', 'pk')
    permission_classes = [AllowAny]


class ArtistListAPIView(ArtistAPIBase, generics.ListAPIView):
    pagination_class = ArtistPagination
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ['stage_name', 'city', 'genres__name']
    ordering_fields = ['stage_name', 'booking_price']

    def get_queryset(self):
        queryset = super().get_queryset()
        available = self.request.query_params.get('available', '').lower()
        if available in ('true', 'false'):
            queryset = queryset.filter(is_available=(available == 'true'))
        return queryset


class ArtistDetailAPIView(ArtistAPIBase, generics.RetrieveAPIView):
    pass


class CanViewFavorites(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.has_perm(
            'bookings.add_booking'
        )


class FavoriteArtistsAPIView(ArtistListAPIView):
    permission_classes = [IsAuthenticated, CanViewFavorites]

    def get_queryset(self):
        return super().get_queryset().filter(favorited_by=self.request.user)
