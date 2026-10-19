from django.urls import path

from backend import views

urlpatterns = [
    # Pagina con las tarjetas
    path('', views.seleccion_personajes, name='seleccion_personajes'),
    # API
    path('api/personajes/', views.listar_personajes, name='listar_personajes'),
    path('api/personajes/seleccionar/', views.seleccionar_personaje, name='seleccionar_personaje'),
    # Abre juego1 con el personaje seleccionado
    path('iniciar-juego/', views.iniciar_juego, name='iniciar_juego'),
]
