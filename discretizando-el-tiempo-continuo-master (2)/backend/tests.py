import json

from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from backend.models import Personaje

# Create your tests here.


class SeleccionPersonajeTests(TestCase):

    def setUp(self):
        self.devil = Personaje.objects.create(nombre='Devil', imagen='statics/personajes/devil.png')
        self.dino = Personaje.objects.create(nombre='Dino', imagen='statics/personajes/dino.png')

    def test_slug_se_genera_solo(self):
        self.assertEqual(self.devil.slug, 'devil')

    def test_get_lista_personajes(self):
        resp = self.client.get(reverse('listar_personajes'))
        self.assertEqual(resp.status_code, 200)
        nombres = [p['nombre'] for p in resp.json()['personajes']]
        self.assertEqual(nombres, ['Devil', 'Dino'])
        self.assertEqual(resp.json()['personajes'][0]['imagen'], '/statics/personajes/devil.png')

    def test_post_selecciona_solo_uno(self):
        url = reverse('seleccionar_personaje')
        self.client.post(url, json.dumps({'slug': 'devil'}), content_type='application/json')
        resp = self.client.post(url, json.dumps({'slug': 'dino'}), content_type='application/json')
        self.assertEqual(resp.status_code, 200)
        self.devil.refresh_from_db()
        self.dino.refresh_from_db()
        self.assertFalse(self.devil.seleccionado)
        self.assertTrue(self.dino.seleccionado)

    def test_post_errores(self):
        url = reverse('seleccionar_personaje')
        self.assertEqual(self.client.post(url, 'no-json', content_type='application/json').status_code, 400)
        self.assertEqual(self.client.post(url, '{}', content_type='application/json').status_code, 400)
        resp = self.client.post(url, json.dumps({'slug': 'nadie'}), content_type='application/json')
        self.assertEqual(resp.status_code, 404)
        self.assertEqual(self.client.get(url).status_code, 405)

    def test_post_sin_csrf_es_rechazado(self):
        client = self.client_class(enforce_csrf_checks=True)
        resp = client.post(reverse('seleccionar_personaje'), json.dumps({'slug': 'devil'}),
                           content_type='application/json')
        self.assertEqual(resp.status_code, 403)

    def test_seed_no_duplica(self):
        call_command('seed_personajes', verbosity=0)
        call_command('seed_personajes', verbosity=0)
        self.assertEqual(Personaje.objects.count(), 4)  # Devil, Dino (setUp) + Auto, Skarleth
        self.assertTrue(Personaje.objects.filter(slug='skarleth').exists())
