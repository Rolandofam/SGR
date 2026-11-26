from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q, Sum
from django.shortcuts import render
from rest_framework import filters, permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import (
    Material,
    PuntoAcopio,
    RelPuntoUsuario,
    RelPuntoUsuarioMaterial,
    Usuario,
)
from .permissions import IsAdminOrReadOnly
from .serializers import (
    ChangePasswordSerializer,
    MaterialSerializer,
    PuntoAcopioSerializer,
    RelPuntoUsuarioCreateSerializer,
    RelPuntoUsuarioMaterialCreateSerializer,
    RelPuntoUsuarioMaterialSerializer,
    RelPuntoUsuarioSerializer,
    UserSerializer,
    UsuarioRegistrationSerializer,
    UsuarioSerializer,
)


# @login_required
def dashboard_view(request):
    return render(request, 'dashboard.html')


# @login_required
def puntos_acopio_view(request):
    return render(request, 'puntos_acopio.html')


# @login_required
def materiales_view(request):
    return render(request, 'materiales.html')


# @login_required
def entregas_view(request):
    return render(request, 'entregas.html')


# @login_required
def reportes_view(request):
    return render(request, 'reportes.html')


def login_view(request):
    return render(request, 'login.html')


def register_view(request):
    return render(request, 'register.html')

# ══════════════════════════════════════════════
# VIEWSETS PRINCIPALES (CRUD Completo, Con permisos JWT)
# ══════════════════════════════════════════════


class PuntoAcopioViewSet(viewsets.ModelViewSet):
    """
    CRUD completo para Puntos de Acopio.

    list:   GET    /api/puntos-acopio/
    create: POST   /api/puntos-acopio/
    read:   GET    /api/puntos-acopio/{id}/
    update: PUT    /api/puntos-acopio/{id}/
    delete: DELETE /api/puntos-acopio/{id}/
    """
    queryset = PuntoAcopio.objects.all()
    serializer_class = PuntoAcopioSerializer
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['pun_nombre', 'pun_direccion']
    ordering_fields = ['pun_nombre', 'pk_puntoacopio']


class UsuarioViewSet(viewsets.ModelViewSet):
    """
    CRUD completo para Usuarios.

    list:   GET    /api/usuarios/
    create: POST   /api/usuarios/
    read:   GET    /api/usuarios/{id}/
    update: PUT    /api/usuarios/{id}/
    delete: DELETE /api/usuarios/{id}/
    """
    queryset = Usuario.objects.all()
    serializer_class = UsuarioSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['usu_nombre', 'usu_paterno',
                     'usu_materno', 'usu_telefono']
    ordering_fields = ['usu_paterno', 'usu_nombre']


class MaterialViewSet(viewsets.ModelViewSet):
    """
    CRUD completo para Materiales.

    list:   GET    /api/materiales/
    create: POST   /api/materiales/
    read:   GET    /api/materiales/{id}/
    update: PUT    /api/materiales/{id}/
    delete: DELETE /api/materiales/{id}/
    """
    queryset = Material.objects.all()
    serializer_class = MaterialSerializer
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['mat_tipo', 'mat_descripcion']
    ordering_fields = ['mat_tipo']


# ══════════════════════════════════════════════
# VIEWSETS DE RELACIONES
# ══════════════════════════════════════════════

class RelPuntoUsuarioViewSet(viewsets.ModelViewSet):
    """
    CRUD para Relaciones Punto-Usuario (Entregas).

    list:       GET    /api/entregas/
    create:     POST   /api/entregas/
    read:       GET    /api/entregas/{id}/
    update:     PUT    /api/entregas/{id}/
    delete:     DELETE /api/entregas/{id}/

    Acciones adicionales:
    - GET /api/entregas/{id}/materiales/  → Lista materiales de una entrega
    """
    queryset = RelPuntoUsuario.objects.select_related(
        'fk_pkpuntoacopio', 'fk_pkusuario'
    ).prefetch_related('materiales').all()
    serializer_class = RelPuntoUsuarioSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = [
        'fk_pkpuntoacopio__pun_nombre',
        'fk_pkusuario__usu_nombre',
        'fk_pkusuario__usu_paterno'
    ]
    ordering_fields = ['rpu_fechaentrega', 'pk_puntousuario']

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return RelPuntoUsuarioCreateSerializer
        return RelPuntoUsuarioSerializer

    @action(detail=True, methods=['get'], url_path='materiales')
    def materiales(self, request, pk=None):
        """
        GET /api/entregas/{id}/materiales/
        Retorna todos los materiales asociados a una entrega específica.
        """
        entrega = self.get_object()
        materiales = entrega.materiales.select_related('fk_pkmaterial').all()
        serializer = RelPuntoUsuarioMaterialSerializer(materiales, many=True)
        return Response(serializer.data)


class RelPuntoUsuarioMaterialViewSet(viewsets.ModelViewSet):
    """
    CRUD para Registros de Materiales en entregas.

    list:   GET    /api/registros-materiales/
    create: POST   /api/registros-materiales/
    read:   GET    /api/registros-materiales/{id}/
    update: PUT    /api/registros-materiales/{id}/
    delete: DELETE /api/registros-materiales/{id}/
    """
    queryset = RelPuntoUsuarioMaterial.objects.select_related(
        'fk_pkmaterial', 'fk_pkpuntousuario'
    ).all()
    serializer_class = RelPuntoUsuarioMaterialSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['pum_tipo', 'pum_empresatransporte']
    ordering_fields = ['pum_fecha', 'pum_peso']

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return RelPuntoUsuarioMaterialCreateSerializer
        return RelPuntoUsuarioMaterialSerializer


# ══════════════════════════════════════════════
# ENDPOINTS DE REPORTES Y ESTADÍSTICAS
# ══════════════════════════════════════════════

class ReporteEntregasView(APIView):
    """
    GET /api/reportes/entregas/
    Retorna un resumen de todas las entregas con totales.

    Query params opcionales:
    - fecha_inicio: YYYY-MM-DD
    - fecha_fin: YYYY-MM-DD
    - punto_acopio: ID del punto de acopio
    """

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        queryset = RelPuntoUsuario.objects.select_related(
            'fk_pkpuntoacopio', 'fk_pkusuario'
        ).prefetch_related('materiales')

        # Filtros
        fecha_inicio = request.query_params.get('fecha_inicio')
        fecha_fin = request.query_params.get('fecha_fin')
        punto_acopio_id = request.query_params.get('punto_acopio')

        if fecha_inicio:
            queryset = queryset.filter(rpu_fechaentrega__gte=fecha_inicio)
        if fecha_fin:
            queryset = queryset.filter(rpu_fechaentrega__lte=fecha_fin)
        if punto_acopio_id:
            queryset = queryset.filter(fk_pkpuntoacopio_id=punto_acopio_id)

        resultados = []
        for entrega in queryset:
            materiales_data = []
            peso_total = 0
            for mat in entrega.materiales.all():
                peso_total += float(mat.pum_peso)
                materiales_data.append({
                    'material': mat.fk_pkmaterial.mat_tipo,
                    'peso': float(mat.pum_peso),
                    'tipo': mat.pum_tipo,
                    'empresa_transporte': mat.pum_empresatransporte
                })

            resultados.append({
                'pk_entrega': entrega.pk_puntousuario,
                'punto_acopio': entrega.fk_pkpuntoacopio.pun_nombre,
                'usuario': f"{entrega.fk_pkusuario.usu_paterno} "
                           f"{entrega.fk_pkusuario.usu_materno} "
                           f"{entrega.fk_pkusuario.usu_nombre}",
                'fecha_entrega': entrega.rpu_fechaentrega,
                'total_materiales': entrega.materiales.count(),
                'peso_total_kg': peso_total,
                'materiales': materiales_data
            })

        return Response({
            'total_entregas': len(resultados),
            'peso_total_general_kg': sum(r['peso_total_kg'] for r in resultados),
            'entregas': resultados
        })


class ResumenMaterialesView(APIView):
    """
    GET /api/reportes/resumen-materiales/
    Retorna un resumen agrupado por tipo de material.

    Query params opcionales:
    - fecha_inicio: YYYY-MM-DD
    - fecha_fin: YYYY-MM-DD
    """

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        fecha_inicio = request.query_params.get('fecha_inicio')
        fecha_fin = request.query_params.get('fecha_fin')

        queryset = RelPuntoUsuarioMaterial.objects.select_related(
            'fk_pkmateria')

        if fecha_inicio:
            queryset = queryset.filter(
                fk_pkpuntousuario__rpu_fechaentrega__gte=fecha_inicio
            )
        if fecha_fin:
            queryset = queryset.filter(
                fk_pkpuntousuario__rpu_fechaentrega__lte=fecha_fin
            )

        resumen = queryset.values(
            'fk_pkmaterial__mat_tipo'
        ).annotate(
            total_peso=Sum('pum_peso'),
            total_registros=Count('pk_puntomaterial')
        ).order_by('-total_peso')

        datos = [
            {
                'mat_tipo': item['fk_pkmaterial__mat_tipo'],
                'total_peso_kg': float(item['total_peso'] or 0),
                'total_registros': item['total_registros']
            }
            for item in resumen
        ]

        return Response({
            'total_tipos': len(datos),
            'peso_total_kg': sum(d['total_peso_kg'] for d in datos),
            'resumen': datos
        })


class EstadisticasPuntoAcopioView(APIView):
    """
    GET /api/reportes/estadisticas-punto-acopio/
    Estadísticas por punto de acopio.
    """

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        puntos = PuntoAcopio.objects.annotate(
            total_entregas=Count('relaciones_punto_usuario'),
            total_materiales=Count('relaciones_punto_usuario__materiales'),
            peso_total=Sum('relaciones_punto_usuario__materiales__pum_peso')
        ).order_by('-total_entregas')

        datos = [
            {
                'pk_puntoacopio': p.pk_puntoacopio,
                'nombre': p.pun_nombre,
                'direccion': p.pun_direccion,
                'telefono': p.pun_telefono,
                'total_entregas': p.total_entregas,
                'total_materiales': p.total_materiales,
                'peso_total_kg': float(p.peso_total or 0)
            }
            for p in puntos
        ]

        return Response({
            'total_puntos': len(datos),
            'estadisticas': datos
        })


class EstadisticasUsuarioView(APIView):
    """
    GET /api/reportes/estadisticas-usuario/
    Estadísticas por usuario (quién más ha entregado).
    """

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        usuarios = Usuario.objects.annotate(
            total_entregas=Count('relaciones_usuario'),
            total_materiales=Count('relaciones_usuario__materiales'),
            peso_total=Sum('relaciones_usuario__materiales__pum_peso')
        ).order_by('-total_entregas')

        datos = [
            {
                'pk_usuario': u.pk_usuario,
                'nombre_completo': f"{u.usu_paterno} {u.usu_materno} {u.usu_nombre}",
                'telefono': u.usu_telefono,
                'total_entregas': u.total_entregas,
                'total_materiales': u.total_materiales,
                'peso_total_kg': float(u.peso_total or 0)
            }
            for u in usuarios
        ]

        return Response({
            'total_usuarios': len(datos),
            'estadisticas': datos
        })


# ══════════════════════════════════════════════
# ENDPOINT DE BÚSQUEDA GLOBAL
# ══════════════════════════════════════════════

class BusquedaGlobalView(APIView):
    """
    GET /api/busqueda/?q=texto
    Busca en puntos de acopio, usuarios y materiales.
    """

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        query = request.query_params.get('q', '').strip()

        if not query:
            return Response(
                {'error': 'El parámetro "q" es requerido.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        puntos = PuntoAcopio.objects.filter(
            Q(pun_nombre__icontains=query) | Q(pun_direccion__icontains=query)
        ).values('pk_puntoacopio', 'pun_nombre', 'pun_direccion')[:10]

        usuarios = Usuario.objects.filter(
            Q(usu_nombre__icontains=query) |
            Q(usu_paterno__icontains=query) |
            Q(usu_materno__icontains=query)
        ).values('pk_usuario', 'usu_nombre', 'usu_paterno', 'usu_materno')[:10]

        materiales = Material.objects.filter(
            Q(mat_tipo__icontains=query) | Q(mat_descripcion__icontains=query)
        ).values('pk_material', 'mat_tipo', 'mat_descripcion')[:10]

        return Response({
            'query': query,
            'puntos_acopio': list(puntos),
            'usuarios': list(usuarios),
            'materiales': list(materiales)
        })


# ══════════════════════════════════════════════
# VIEWSETS DE AUTENTICACIÓN
# ══════════════════════════════════════════════


class RegisterView(APIView):
    """
    POST /api/auth/register/
    Registro de nuevos usuarios.
    """
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = UsuarioRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            return Response({
                'message': 'Usuario creado exitosamente',
                'user': UserSerializer(user).data
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UsuarioProfileView(APIView):
    """
    GET /api/auth/profile/
    PUT /api/auth/profile/
    Obtiene o actualiza el perfil del usuario autenticado.
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        serializer = UserSerializer(request.user)
        return Response(serializer.data)

    def put(self, request):
        serializer = UserSerializer(
            request.user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ChangePasswordView(APIView):
    """
    POST /api/auth/change-password/
    Cambia la contraseña del usuario autenticado.
    """
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = ChangePasswordSerializer(
            data=request.data,
            context={'request': request}
        )
        if serializer.is_valid():
            request.user.set_password(
                serializer.validated_data['new_password'])
            request.user.save()
            return Response({
                'message': 'Contraseña actualizada exitosamente'
            }, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
