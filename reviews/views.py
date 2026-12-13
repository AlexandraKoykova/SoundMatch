from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.urls import reverse_lazy
from django.views.generic import (ListView,DetailView,CreateView,)

from .models import Review
from .forms import ReviewForm

class ReviewListView(ListView):
    model = Review
    template_name = 'reviews/reviews-list.html'
    context_object_name = 'reviews'
    ordering = ['-created_at']

class ReviewDetailView(DetailView):
    model = Review
    template_name = 'reviews/review-detail.html'
    context_object_name = 'review'

class ReviewCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    permission_required = "reviews.add_review"

    def form_valid(self, form):
        form.instance.author = self.request.user
        return super().form_valid(form)

    model = Review
    form_class = ReviewForm
    template_name = 'reviews/review-form.html'
    success_url = reverse_lazy('reviews:review_list')



