from django.contrib.auth.mixins import LoginRequiredMixin
from django import forms
from django.urls import reverse_lazy
from django.views.generic import (ListView,DetailView,CreateView,UpdateView,DeleteView,)
from .models import Booking
from .forms import BookingForm,BookingUpdateForm


class BookingListView(LoginRequiredMixin, ListView):
    model = Booking
    template_name = 'bookings/bookings-list.html'
    context_object_name = 'bookings'
    ordering = ['-event_date']

class BookingDetailView(LoginRequiredMixin, DetailView):
    model = Booking
    template_name = 'bookings/booking-detail.html'
    context_object_name = 'booking'

class BookingCreateView(LoginRequiredMixin, CreateView):
    model = Booking
    form_class = BookingForm
    template_name = 'bookings/booking-form.html'
    success_url = reverse_lazy('bookings:booking_list')

class BookingUpdateView(LoginRequiredMixin, UpdateView):
    model = Booking
    form_class = BookingUpdateForm
    template_name = 'bookings/booking-edit.html'
    success_url = reverse_lazy('bookings:booking_list')

class BookingDeleteView(LoginRequiredMixin, DeleteView):
    model = Booking
    template_name = 'bookings/booking-confirm-delete.html'
    success_url = reverse_lazy('bookings:booking_list')


from django.shortcuts import render

# Create your views here.
