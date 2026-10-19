from django.db import models
from django.utils.text import slugify

# Create your models here.
class Personaje(models.Model):
    x = models.IntegerField(default=50)
    y = models.IntegerField(default=50)
    velocidad = models.IntegerField(default=25)
    imagen = models.ImageField(upload_to='statics') 


    nombre = models.CharField(max_length=50, unique=True)
    slug = models.SlugField(max_length=60, unique=True, blank=True)
    seleccionado = models.BooleanField(default=False)

    class Meta:
        ordering = ['id']

    def save(self, *args, **kwargs):
        # Si no viene slug lo generamos a partir del nombre
        if not self.slug:
            self.slug = slugify(self.nombre)
        super().save(*args, **kwargs)

    def to_dict(self):
        """Representacion JSON que consumen los endpoints."""
        return {
            'id': self.id,
            'slug': self.slug,
            'nombre': self.nombre,
            'imagen': self.imagen.url if self.imagen else None,
            'seleccionado': self.seleccionado,
        }

    def __str__(self):
        return self.nombre