from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.urls import reverse_lazy
from django.db.models.deletion import ProtectedError
from django.contrib import messages
from django.shortcuts import redirect, get_object_or_404
from django.views import View
from django.views.generic import (ListView,DetailView,CreateView,UpdateView,DeleteView,)

from .models import Artist
from .forms import ArtistForm



from django.views.generic import ListView
from genres.models import Genre
from .models import Artist


class ArtistListView(ListView):
    model = Artist
    template_name = 'artists/artists-list.html'
    context_object_name = 'artists'

    def get_queryset(self):
        queryset = Artist.objects.prefetch_related('genres')

        search = self.request.GET.get('search', '').strip()
        genre = self.request.GET.get('genre', '')
        sort = self.request.GET.get('sort', '')

        if search:
            queryset = queryset.filter(
                stage_name__icontains=search
            )

        if genre:
            try:
                genre_id = int(genre)
                if not 0 < genre_id <= 9223372036854775807:
                    return queryset.none()
            except ValueError:
                return queryset.none()
            queryset = queryset.filter(genres__pk=genre_id)

        if sort == 'price_asc':
            queryset = queryset.order_by('booking_price')
        elif sort == 'price_desc':
            queryset = queryset.order_by('-booking_price')
        elif sort == 'name':
            queryset = queryset.order_by('stage_name')
        else:
            queryset = queryset.order_by('-created_at')

        return queryset.distinct()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context['genres'] = Genre.objects.all()
        context['selected_search'] = self.request.GET.get('search', '')
        context['selected_genre'] = self.request.GET.get('genre', '')
        context['selected_sort'] = self.request.GET.get('sort', '')

        return context


class ArtistDetailView(DetailView):
    model = Artist
    template_name = 'artists/artist-detail.html'
    context_object_name = 'artist'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['is_favorite'] = (self.request.user.is_authenticated and
                                  self.object.favorited_by.filter(pk=self.request.user.pk).exists())
        return context


class ArtistCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    permission_required = "artists.add_artist"

    def form_valid(self, form):
        form.instance.owner = self.request.user
        return super().form_valid(form)

    model = Artist
    form_class = ArtistForm
    template_name = 'artists/artist-form.html'
    success_url = reverse_lazy('artists:artist_list')


class ArtistUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    permission_required = "artists.change_artist"

    def get_queryset(self):
        return super().get_queryset().filter(owner=self.request.user)

    model = Artist
    form_class = ArtistForm
    template_name = 'artists/artist-form.html'
    success_url = reverse_lazy('artists:artist_list')


class ArtistDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    permission_required = "artists.delete_artist"

    def get_queryset(self):
        return super().get_queryset().filter(owner=self.request.user)

    model = Artist
    template_name = 'artists/artist-confirm-delete.html'
    success_url = reverse_lazy('artists:artist_list')

    def form_valid(self, form):
        try:
            return super().form_valid(form)
        except ProtectedError:
            messages.error(self.request, 'This artist cannot be deleted while bookings exist.')
            return redirect('artists:artist_detail', pk=self.object.pk)
from django.shortcuts import render

# Create your views here.


class FavoriteArtistsView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    permission_required = 'bookings.add_booking'
    template_name = 'artists/favorites.html'
    context_object_name = 'artists'

    def get_queryset(self):
        return self.request.user.favorite_artists.order_by('stage_name')


class FavoriteArtistView(LoginRequiredMixin, PermissionRequiredMixin, View):
    permission_required = 'bookings.add_booking'

    def post(self, request, pk):
        artist = get_object_or_404(Artist, pk=pk)
        if request.POST.get('action') == 'remove':
            artist.favorited_by.remove(request.user)
        elif request.POST.get('action') == 'add':
            artist.favorited_by.add(request.user)
        return redirect('artists:artist_detail', pk=pk)
