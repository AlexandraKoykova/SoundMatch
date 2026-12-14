from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('artists', '0003_owner'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]
    operations = [
        migrations.AddField(
            model_name='artist', name='favorited_by',
            field=models.ManyToManyField(blank=True, related_name='favorite_artists', to=settings.AUTH_USER_MODEL),
        ),
    ]
