
from django.contrib import admin
from .models import Artist


@admin.register(Artist)
class ArtistAdmin(admin.ModelAdmin):
    list_display = ('stage_name', 'owner', 'city', 'is_available')
    search_fields = ('stage_name', 'owner__username')
