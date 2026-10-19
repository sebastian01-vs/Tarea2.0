# Tarea 2: agrega los campos de identificacion al Personaje.
# Se hace en 2 pasos (0003 y 0004) porque puede haber personajes ya creados
# en la BD: primero se agregan los campos como nulos, se rellenan con un valor
# unico y despues (0004) se vuelven obligatorios y unicos.

from django.db import migrations, models


def rellenar_identificadores(apps, schema_editor):
    """Le da un nombre/slug unico a los personajes que ya existian."""
    Personaje = apps.get_model('backend', 'Personaje')
    for personaje in Personaje.objects.filter(nombre__isnull=True):
        personaje.nombre = f'Personaje {personaje.id}'
        personaje.slug = f'personaje-{personaje.id}'
        personaje.save(update_fields=['nombre', 'slug'])


class Migration(migrations.Migration):

    dependencies = [
        ('backend', '0002_personaje_imagen_personaje_velocidad'),
    ]

    operations = [
        migrations.AlterModelOptions(
            name='personaje',
            options={'ordering': ['id']},
        ),
        migrations.AddField(
            model_name='personaje',
            name='nombre',
            field=models.CharField(max_length=50, null=True),
        ),
        migrations.AddField(
            model_name='personaje',
            name='slug',
            field=models.SlugField(max_length=60, null=True, blank=True),
        ),
        migrations.AddField(
            model_name='personaje',
            name='seleccionado',
            field=models.BooleanField(default=False),
        ),
        migrations.RunPython(rellenar_identificadores, migrations.RunPython.noop),
    ]
