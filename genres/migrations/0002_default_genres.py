from django.db import migrations


def add_default_genres(apps, schema_editor):
    Genre = apps.get_model('genres', 'Genre')
    for name in ('Pop', 'Hip-Hop', 'Pop-folk', 'Rock', 'Jazz', 'Electronic'):
        Genre.objects.using(schema_editor.connection.alias).get_or_create(name=name)


class Migration(migrations.Migration):
    dependencies = [('genres', '0001_initial')]
    operations = [migrations.RunPython(add_default_genres, migrations.RunPython.noop)]
