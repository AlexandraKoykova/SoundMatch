from django import forms
from django.contrib.auth.models import Group
from django.db import transaction
from django.contrib.auth.forms import UserCreationForm
from .models import AppUser


class RegisterForm(UserCreationForm):
    role = forms.ChoiceField(choices=[("Clients", "Client"), ("Artists", "Artist")])

    @transaction.atomic
    def save(self, commit=True):
        user = super().save(commit=commit)
        if commit:
            user.groups.add(Group.objects.get(name=self.cleaned_data["role"]))
        return user

    class Meta(UserCreationForm.Meta):
        model = AppUser
        fields = ('username', 'email', 'city')
