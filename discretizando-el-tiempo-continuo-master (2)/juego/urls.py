"""
URL configuration for juego project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    # Tarea 2: seleccion de personajes (pagina + API)
    path('', include('backend.urls')),
]

# Las imagenes del ImageField quedan en <BASE_DIR>/statics/ y su url es
# /statics/<archivo>. Solo en DEBUG las servimos con Django (en prod -> bucket).
urlpatterns += static('/statics/', document_root=settings.BASE_DIR / 'statics')
