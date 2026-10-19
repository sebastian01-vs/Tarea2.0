import json
import subprocess
import sys

from django.conf import settings
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_GET, require_POST

from backend.models import Personaje


_proceso_juego = None


@ensure_csrf_cookie
@require_GET
def seleccion_personajes(request):
    """Renderiza la pagina de seleccion.

    ensure_csrf_cookie obliga a Django a mandar la cookie 'csrftoken',
    que despues el JS lee para poder hacer el POST.
    """
    return render(request, 'backend/seleccion.html')


@require_GET
def listar_personajes(request):
    """GET /api/personajes/ -> lista de todos los personajes disponibles."""
    personajes = [p.to_dict() for p in Personaje.objects.all()]
    return JsonResponse({'personajes': personajes}, status=200)


@require_POST
def seleccionar_personaje(request):
    """POST /api/personajes/seleccionar/

    Body JSON esperado: {"slug": "devil"}
    Marca ese personaje como seleccionado (y desmarca el resto).
    """
    try:
        datos = json.loads(request.body or b'{}')
    except json.JSONDecodeError:
        return JsonResponse({'ok': False, 'error': 'JSON invalido'}, status=400)

    slug = datos.get('slug') if isinstance(datos, dict) else None
    if not slug:
        return JsonResponse({'ok': False, 'error': 'Falta el campo "slug"'}, status=400)

    try:
        personaje = Personaje.objects.get(slug=slug)
    except Personaje.DoesNotExist:
        return JsonResponse({'ok': False, 'error': f'No existe el personaje "{slug}"'}, status=404)

    # Solo puede haber un personaje seleccionado a la vez
    Personaje.objects.exclude(pk=personaje.pk).update(seleccionado=False)
    personaje.seleccionado = True
    personaje.save(update_fields=['seleccionado'])

    request.session['personaje_id'] = personaje.id

    return JsonResponse({
        'ok': True,
        'mensaje': f'Seleccionaste a {personaje.nombre}',
        'personaje': personaje.to_dict(),
    }, status=200)


@require_POST
def iniciar_juego(request):
    """POST /iniciar-juego/ -> abre juego_v1.py en otro proceso.

    Se usa Popen pa que el servidor no se quede pegado esperando a que
    cierren la ventana de OpenCV.
    """
    global _proceso_juego

    personaje = Personaje.objects.filter(seleccionado=True).first()
    if personaje is None:
        return JsonResponse({'ok': False, 'error': 'Primero selecciona un personaje'}, status=400)

    if _proceso_juego is not None and _proceso_juego.poll() is None:
        return JsonResponse({'ok': False, 'error': 'Ya hay un juego abierto, cierralo primero'}, status=409)

    try:
        _proceso_juego = subprocess.Popen([sys.executable, 'juego_v1.py'], cwd=settings.BASE_DIR)
    except OSError as error:
        return JsonResponse({'ok': False, 'error': f'No se pudo abrir el juego: {error}'}, status=500)

    try:
        codigo = _proceso_juego.wait(timeout=1)
    except subprocess.TimeoutExpired:
        codigo = None

    if codigo is not None and codigo != 0:
        return JsonResponse({
            'ok': False,
            'error': f'El juego se cerro con error (codigo {codigo}), revisa la consola del servidor',
        }, status=500)

    return JsonResponse({
        'ok': True,
        'mensaje': f'Juego iniciado con {personaje.nombre}',
        'pid': _proceso_juego.pid,
    }, status=200)
