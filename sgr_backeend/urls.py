"""
URL configuration for sgr_backeend project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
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
from django.contrib import admin
from django.urls import include, path
from rest_framework.decorators import api_view
from rest_framework.response import Response


@api_view(['GET'])
def api_root(request):
    """Endpoint raíz con documentación de la API."""
    return Response({
        'mensaje': 'SGR API - Sistema de Gestión de Recolección',
        'version': '1.0.0',
        'endpoints': {
            'CRUD': {
                'puntos_acopio': '/api/puntos-acopio/',
                'usuarios': '/api/usuarios/',
                'materiales': '/api/materiales/',
                'entregas': '/api/entregas/',
                'registros_materiales': '/api/registros-materiales/',
            },
            'Reportes': {
                'entregas': '/api/reportes/entregas/',
                'resumen_materiales': '/api/reportes/resumen-materiales/',
                'estadisticas_punto_acopio': '/api/reportes/estadisticas-punto-acopio/',
                'estadisticas_usuario': '/api/reportes/estadisticas-usuario/',
            },
            'Búsqueda': {
                'global': '/api/busqueda/?q=texto',
            }
        }
    })

urlpatterns = [
    path("admin/", admin.site.urls),
    path('api/', api_root, name='api-root'),
    path('api/', include('app_sgr.urls')),
]
