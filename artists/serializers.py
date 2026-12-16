from rest_framework import serializers

from .models import Artist


class ArtistSerializer(serializers.ModelSerializer):
    genres = serializers.SlugRelatedField(
        many=True, read_only=True, slug_field='name'
    )

    class Meta:
        model = Artist
        fields = (
            'id', 'stage_name', 'bio', 'city', 'booking_price',
            'profile_image', 'genres', 'is_available',
        )
        read_only_fields = fields
