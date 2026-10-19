# Tarea 2: ya con los datos rellenados en 0003, nombre y slug pasan a ser
# obligatorios y unicos (identifican al personaje de forma univoca).

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('backend', '0003_personaje_identificacion'),
    ]

    operations = [
        migrations.AlterField(
            model_name='personaje',
            name='nombre',
            field=models.CharField(max_length=50, unique=True),
        ),
        migrations.AlterField(
            model_name='personaje',
            name='slug',
            field=models.SlugField(max_length=60, unique=True, blank=True),
        ),
    ]
