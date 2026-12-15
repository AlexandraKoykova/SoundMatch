from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.urls import reverse_lazy
from django.views.generic import (ListView,DetailView,CreateView,UpdateView,DeleteView,)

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




class ReviewOwnerMixin(LoginRequiredMixin, PermissionRequiredMixin):
    def get_queryset(self):
        return super().get_queryset().filter(author=self.request.user)


class ReviewUpdateView(ReviewOwnerMixin, UpdateView):
    model = Review
    permission_required = 'reviews.change_review'
    form_class = ReviewForm
    template_name = 'reviews/review-form.html'

    def get_success_url(self):
        return reverse_lazy('reviews:review_detail', kwargs={'pk': self.object.pk})


class ReviewDeleteView(ReviewOwnerMixin, DeleteView):
    model = Review
    permission_required = 'reviews.delete_review'
    template_name = 'reviews/review-confirm-delete.html'
    success_url = reverse_lazy('reviews:review_list')
