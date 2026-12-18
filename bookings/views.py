from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.db import IntegrityError, transaction
from django.db.models import Q
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from artists.models import Artist
from .models import Booking, BookingNotification
from .forms import BookingForm, BookingUpdateForm, BookingStatusForm

class BookingAccessMixin(LoginRequiredMixin, PermissionRequiredMixin):
    permission_required = 'bookings.view_booking'

    def get_queryset(self):
        return super().get_queryset().filter(Q(client=self.request.user) | Q(artist__owner=self.request.user))

class BookingListView(BookingAccessMixin, ListView):
    model = Booking
    template_name = 'bookings/bookings-list.html'
    context_object_name = 'bookings'
    ordering = ['-event_date']

class BookingDetailView(BookingAccessMixin, DetailView):
    model = Booking
    template_name = 'bookings/booking-detail.html'
    context_object_name = 'booking'

class BookingCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    permission_required = 'bookings.add_booking'
    model = Booking
    form_class = BookingForm
    template_name = 'bookings/booking-form.html'
    success_url = reverse_lazy('bookings:booking_list')

    def get_initial(self):
        initial = super().get_initial()
        artist_id = self.request.GET.get('artist', '')
        try:
            artist_id = int(artist_id)
            if 0 < artist_id <= 9223372036854775807:
                artist = Artist.objects.filter(pk=artist_id, is_available=True).first()
                if artist:
                    initial['artist'] = artist.pk
        except ValueError:
            pass
        return initial

    @transaction.atomic
    def form_valid(self, form):
        form.instance.client = self.request.user
        response = super().form_valid(form)
        BookingNotification.objects.get_or_create(booking=self.object)
        return response

class BookingUpdateView(BookingAccessMixin, UpdateView):
    permission_required = 'bookings.change_booking'
    model = Booking
    template_name = 'bookings/booking-edit.html'
    success_url = reverse_lazy('bookings:booking_list')

    def get_queryset(self):
        return super().get_queryset().filter(Q(client=self.request.user, status=Booking.StatusChoices.PENDING) | Q(artist__owner=self.request.user))

    def form_valid(self, form):
        try:
            with transaction.atomic():
                return super().form_valid(form)
        except IntegrityError:
            if form.instance.status != Booking.StatusChoices.CONFIRMED:
                raise
            form.add_error(None, 'This artist already has a confirmed booking on that date.')
            return self.form_invalid(form)

    def get_form_class(self):
        if self.object.artist.owner_id == self.request.user.pk:
            return BookingStatusForm
        return BookingUpdateForm

class BookingDeleteView(BookingAccessMixin, DeleteView):
    permission_required = 'bookings.delete_booking'
    model = Booking
    template_name = 'bookings/booking-confirm-delete.html'
    success_url = reverse_lazy('bookings:booking_list')

    def get_queryset(self):
        return super().get_queryset().filter(client=self.request.user, status=Booking.StatusChoices.PENDING)
