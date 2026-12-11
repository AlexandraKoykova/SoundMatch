from django.contrib.auth.forms import UserCreationForm
from .models import AppUser


class RegisterForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = AppUser
        fields = ('username', 'email', 'city')
