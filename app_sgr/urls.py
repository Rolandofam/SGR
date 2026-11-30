from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register(r'puntos-acopio', views.PuntoAcopioViewSet,
                basename='puntoacopio')
router.register(r'usuarios', views.UsuarioViewSet, basename='usuario')
router.register(r'materiales', views.MaterialViewSet, basename='material')
router.register(r'entregas', views.RelPuntoUsuarioViewSet, basename='entrega')
router.register(r'registros-materiales',
                views.RelPuntoUsuarioMaterialViewSet, basename='registromaterial')

urlpatterns = [
    # ══════════════════════════════════════════
    # AUTENTICACIÓN JWT
    # ══════════════════════════════════════════
    path('auth/register/', views.RegisterView.as_view(), name='register'),
    path('auth/profile/', views.UsuarioProfileView.as_view(), name='profile'),
    path('auth/change-password/',
         views.ChangePasswordView.as_view(), name='change-password'),

    # ViewSets (CRUD automático)
    path('', include(router.urls)),

    # Reportes y Estadísticas
    path('reportes/entregas/',
         views.ReporteEntregasView.as_view(),
         name='reporte-entregas'),

    path('reportes/resumen-materiales/',
         views.ResumenMaterialesView.as_view(),
         name='resumen-materiales'),

    path('reportes/estadisticas-punto-acopio/',
         views.EstadisticasPuntoAcopioView.as_view(),
         name='estadisticas-punto-acopio'),

    path('reportes/estadisticas-usuario/',
         views.EstadisticasUsuarioView.as_view(),
         name='estadisticas-usuario'),

    # Búsqueda global
    path('busqueda/',
         views.BusquedaGlobalView.as_view(),
         name='busqueda-global'),
]
