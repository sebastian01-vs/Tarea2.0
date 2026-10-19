"""
Comando para poblar la BD con personajes.

Uso:
    python manage.py seed_personajes
    python manage.py seed_personajes --agregar "Pikachu=/ruta/a/pikachu.png" --agregar "Mario=mario.jpg"

- Siempre crea (si no existen) los personajes iniciales de PERSONAJES_INICIALES.
- Con --agregar se pueden sumar N personajes mas sin tocar el codigo.
- Usa get_or_create por nombre, asi que correrlo varias veces NO duplica nada.
"""
import shutil
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.utils.text import slugify

from backend.models import Personaje

# Las rutas son relativas a MEDIA_ROOT (BASE_DIR), igual que lo que guarda el ImageField
PERSONAJES_INICIALES = [
    {'nombre': 'Devil', 'imagen': 'statics/personajes/devil.png', 'velocidad': 25},
    {'nombre': 'Auto', 'imagen': 'statics/2523a30408b613d375000bf2c7774198.jpg', 'velocidad': 35},
    {'nombre': 'Dino', 'imagen': 'statics/personajes/dino.png', 'velocidad': 20},
    {'nombre': 'Skarleth', 'imagen': 'statics/personajes/skarleth.jpg', 'velocidad': 30},  # mi perrita 🐶
]

# Carpeta donde se copian las imagenes de los personajes agregados con --agregar
CARPETA_PERSONAJES = Path('statics') / 'personajes'


class Command(BaseCommand):
    help = 'Crea los personajes iniciales (Devil, Auto, Dino, Skarleth) y opcionalmente N mas.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--agregar',
            action='append',
            default=[],
            metavar='NOMBRE=RUTA_IMAGEN',
            help='Personaje extra a crear. Se puede repetir varias veces.',
        )

    def handle(self, *args, **options):
        personajes = list(PERSONAJES_INICIALES)
        for extra in options['agregar']:
            personajes.append(self._parsear_extra(extra))

        verbose = options['verbosity'] > 0
        creados = 0
        for datos in personajes:
            personaje, creado = Personaje.objects.get_or_create(
                nombre=datos['nombre'],
                defaults={
                    'slug': slugify(datos['nombre']),
                    'imagen': datos['imagen'],
                    'velocidad': datos.get('velocidad', 25),
                },
            )
            if creado:
                creados += 1
            if verbose:
                if creado:
                    self.stdout.write(self.style.SUCCESS(f'  + creado: {personaje.nombre} ({personaje.slug})'))
                else:
                    self.stdout.write(f'  = ya existia: {personaje.nombre}')

        if verbose:
            total = Personaje.objects.count()
            self.stdout.write(self.style.SUCCESS(f'Listo. Nuevos: {creados} | Total en BD: {total}'))

    def _parsear_extra(self, texto):
        """Convierte 'Nombre=ruta/imagen.png' en un dict y copia la imagen a statics/personajes/."""
        if '=' not in texto:
            raise CommandError(f'Formato invalido "{texto}". Usa NOMBRE=RUTA_IMAGEN')

        nombre, ruta = (parte.strip() for parte in texto.split('=', 1))
        origen = Path(ruta).expanduser()
        if not nombre or not origen.is_file():
            raise CommandError(f'Nombre vacio o la imagen "{ruta}" no existe')

        # Copiamos la imagen dentro de MEDIA_ROOT para que Django la pueda servir
        destino_rel = CARPETA_PERSONAJES / f'{slugify(nombre)}{origen.suffix.lower()}'
        destino_abs = Path(settings.MEDIA_ROOT) / destino_rel
        destino_abs.parent.mkdir(parents=True, exist_ok=True)
        if origen.resolve() != destino_abs.resolve():
            shutil.copy(origen, destino_abs)

        return {'nombre': nombre, 'imagen': destino_rel.as_posix()}
