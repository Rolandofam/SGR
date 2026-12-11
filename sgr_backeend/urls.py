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
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
    TokenVerifyView,
)
from app_sgr import views as app_views

@api_view(['GET'])
@permission_classes([AllowAny])
def api_root(request):
    """Endpoint raíz con documentación de la API."""
    return Response({
        'mensaje': 'SGR API - Sistema de Gestión de Recolección',
        'version': '2.0.0 (con JWT)',
        'autenticacion': {
            'login': '/api/auth/token/',
            'refresh': '/api/auth/token/refresh/',
            'verify': '/api/auth/token/verify/',
            'register': '/api/auth/register/',
            'profile': '/api/auth/profile/',
            'change_password': '/api/auth/change-password/',
        },
        'endpoints_protegidos': {
            'CRUD': {
                'puntos_acopio': '/api/puntos-acopio/',
                # 'usuarios': '/api/usuarios/',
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
    # Vistas de templates
    path('login/', app_views.login_view, name='login'),
    path('register/', app_views.register_view, name='registerusu'),
    path('dashboard/', app_views.dashboard_view, name='dashboard'),
    path('puntos-acopio/', app_views.puntos_acopio_view, name='puntos_acopio'),
    path('materiales/', app_views.materiales_view, name='materiales'),
    path('entregas/', app_views.entregas_view, name='entregas'),
    path('reportes/', app_views.reportes_view, name='reportes'),
    # ══════════════════════════════════════════
    # ENDPOINTS JWT (Simple JWT)
    # ══════════════════════════════════════════
    path('api/auth/token/', TokenObtainPairView.as_view(),
         name='token_obtain_pair'),
    path('api/auth/token/refresh/',
         TokenRefreshView.as_view(), name='token_refresh'),
    path('api/auth/token/verify/', TokenVerifyView.as_view(), name='token_verify'),
    # API Root
    path('api/', api_root, name='api-root'),
    # App SGR
    path('api/', include('app_sgr.urls')),
]
