from django import forms
from .models import Artist


class ArtistForm(forms.ModelForm):
    class Meta:
        model = Artist
        fields = [
            'stage_name',
            'real_name',
            'bio',
            'city',
            'booking_price',
            'profile_image',
            'genres',
            'is_available',
        ]
        labels = {
            'stage_name': 'Stage Name',
            'real_name': 'Real Name',
            'bio': 'Biography',
            'city': 'City',
            'booking_price': 'Booking Price (€)',
            'profile_image': 'Profile Image',
            'genres': 'Music Genres',
            'is_available': 'Available for Bookings',
        }
        widgets = {
            'stage_name': forms.TextInput(attrs={
                'placeholder': 'Enter artist stage name',
            }),
            'real_name': forms.TextInput(attrs={
                'placeholder': 'Enter real name (optional)',
            }),
            'bio': forms.Textarea(attrs={
                'placeholder': 'Tell us about the artist',
                'rows': 4,
            }),
            'city': forms.TextInput(attrs={
                'placeholder': 'e.g. Sofia',
            }),
            'booking_price': forms.NumberInput(attrs={
                'placeholder': 'Enter booking price',
                'min': 0,
            }),
            'profile_image': forms.ClearableFileInput(),

            'genres': forms.CheckboxSelectMultiple(),
        }
        help_texts = {
            'booking_price': 'Enter the price in EUR.',
            'genres': 'Select one or more music genres.',
        }
    def clean_booking_price(self):
        price = self.cleaned_data['booking_price']

        if price <= 0:
            raise forms.ValidationError(
                'Booking price must be greater than zero.'
            )
        return price

    def clean_profile_image(self):
        image = self.cleaned_data.get('profile_image')
        if image and hasattr(image, 'image'):
            if image.size > 5 * 1024 * 1024:
                raise forms.ValidationError('Please choose an image smaller than 5 MB.')
            if image.image.format not in {'JPEG', 'PNG', 'GIF', 'WEBP'}:
                raise forms.ValidationError('Choose a JPEG, PNG, GIF or WebP image.')
            extensions = {'JPEG': {'.jpg', '.jpeg'}, 'PNG': {'.png'},
                          'GIF': {'.gif'}, 'WEBP': {'.webp'}}
            from pathlib import Path
            if Path(image.name).suffix.lower() not in extensions[image.image.format]:
                raise forms.ValidationError('The file extension must match the image format.')
        return image
