from django.contrib.auth.models import User
from rest_framework import serializers

from .models import (
    Material,
    PuntoAcopio,
    RelPuntoUsuario,
    RelPuntoUsuarioMaterial,
    Usuario,
)

# ─────────────────────────────────────────────
# SERIALIZADORES BÁSICOS
# ─────────────────────────────────────────────


class PuntoAcopioSerializer(serializers.ModelSerializer):
    class Meta:
        model = PuntoAcopio
        fields = '__all__'


class UsuarioSerializer(serializers.ModelSerializer):
    class Meta:
        model = Usuario
        fields = '__all__'


class MaterialSerializer(serializers.ModelSerializer):
    class Meta:
        model = Material
        fields = '__all__'


# ─────────────────────────────────────────────
# SERIALIZADORES ANIDADOS
# ─────────────────────────────────────────────

class RelPuntoUsuarioMaterialSerializer(serializers.ModelSerializer):
    # Campos de solo lectura para mostrar datos relacionados
    material_tipo = serializers.CharField(
        source='fk_pkmaterial.mat_tipo', read_only=True
    )
    material_descripcion = serializers.CharField(
        source='fk_pkmaterial.mat_descripcion', read_only=True
    )

    class Meta:
        model = RelPuntoUsuarioMaterial
        fields = '__all__'
        extra_fields = ['material_tipo', 'material_descripcion']


class RelPuntoUsuarioSerializer(serializers.ModelSerializer):
    # Datos anidados de solo lectura
    punto_acopio_nombre = serializers.CharField(
        source='fk_pkpuntoacopio.pun_nombre', read_only=True
    )
    usuario_nombre_completo = serializers.SerializerMethodField()
    materiales = RelPuntoUsuarioMaterialSerializer(many=True, read_only=True)

    class Meta:
        model = RelPuntoUsuario
        fields = '__all__'

    def get_usuario_nombre_completo(self, obj):
        return f"{obj.fk_pkusuario.usu_paterno} {obj.fk_pkusuario.usu_materno} {obj.fk_pkusuario.usu_nombre}"


# ─────────────────────────────────────────────
# SERIALIZADORES DE ESCRITURA (CREATE/UPDATE)
# ─────────────────────────────────────────────

class RelPuntoUsuarioCreateSerializer(serializers.ModelSerializer):
    """Serializer para crear una relación Punto-Usuario."""

    class Meta:
        model = RelPuntoUsuario
        fields = ['rpu_fechaentrega', 'fk_pkpuntoacopio', 'fk_pkusuario']


class RelPuntoUsuarioMaterialCreateSerializer(serializers.ModelSerializer):
    """Serializer para crear un registro de material."""

    class Meta:
        model = RelPuntoUsuarioMaterial
        fields = [
            'pum_peso', 'pum_tipo', 'pum_fecha',
            'pum_empresatransporte', 'fk_pkpuntousuario', 'fk_pkmaterial'
        ]


# ─────────────────────────────────────────────
# SERIALIZADORES DE REPORTE / ESTADÍSTICAS
# ─────────────────────────────────────────────

class ReporteEntregaSerializer(serializers.Serializer):
    """Serializer para reportes de entregas."""
    punto_acopio = serializers.CharField()
    usuario = serializers.CharField()
    fecha_entrega = serializers.DateField()
    total_materiales = serializers.IntegerField()
    peso_total = serializers.DecimalField(max_digits=12, decimal_places=2)
    materiales = serializers.ListField(child=serializers.DictField())


class ResumenMaterialSerializer(serializers.Serializer):
    """Serializer para resumen por tipo de material."""
    mat_tipo = serializers.CharField()
    total_peso = serializers.DecimalField(max_digits=12, decimal_places=2)
    total_registros = serializers.IntegerField()

# ══════════════════════════════════════════════
# SERIALIZADORES DE AUTENTICACIÓN
# ══════════════════════════════════════════════


class UsuarioRegistrationSerializer(serializers.ModelSerializer):
    """Serializer para registro de nuevos usuarios."""
    password = serializers.CharField(write_only=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name',
                  'password', 'password_confirm']

    def validate(self, attrs):
        if attrs['password'] != attrs.pop('password_confirm'):
            raise serializers.ValidationError(
                {'password': 'Las contraseñas no coinciden.'}
            )
        return attrs

    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data.get('email', ''),
            first_name=validated_data.get('first_name', ''),
            last_name=validated_data.get('last_name', ''),
            password=validated_data['password']
        )
        return user


class UserSerializer(serializers.ModelSerializer):
    """Serializer para información del usuario autenticado."""
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name',
                  'is_staff', 'date_joined']
        read_only_fields = fields


class ChangePasswordSerializer(serializers.Serializer):
    """Serializer para cambiar contraseña."""
    old_password = serializers.CharField(required=True)
    new_password = serializers.CharField(required=True, min_length=8)

    def validate_old_password(self, value):
        user = self.context['request'].user
        if not user.check_password(value):
            raise serializers.ValidationError("Contraseña actual incorrecta.")
        return value


# ══════════════════════════════════════════════
# SERIALIZADORES DEL DOMINIO
# ══════════════════════════════════════════════

# class PuntoAcopioSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = PuntoAcopio
#         fields = '__all__'


# class MaterialSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = Material
#         fields = '__all__'


class RelPuntoUsuarioMateriaSerializer(serializers.ModelSerializer):
    material_tipo = serializers.CharField(
        source='fk_pkmateria.mat_tipo', read_only=True
    )
    material_descripcion = serializers.CharField(
        source='fk_pkmateria.mat_descripcion', read_only=True
    )

    class Meta:
        model = RelPuntoUsuarioMaterial
        fields = '__all__'


# class RelPuntoUsuarioSerializer(serializers.ModelSerializer):
#     punto_acopio_nombre = serializers.CharField(
#         source='fk_pkpuntoacopio.pun_nombre', read_only=True
#     )
#     usuario_nombre_completo = serializers.SerializerMethodField()
#     materiales = RelPuntoUsuarioMateriaSerializer(many=True, read_only=True)

#     class Meta:
#         model = RelPuntoUsuario
#         fields = '__all__'

#     def get_usuario_nombre_completo(self, obj):
#         return f"{obj.fk_pkusuario.usu_paterno} {obj.fk_pkusuario.usu_materno} {obj.fk_pkusuario.usu_nombre}"


# class RelPuntoUsuarioCreateSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = RelPuntoUsuario
#         fields = ['rpu_fechaentrega', 'fk_pkpuntoacopio', 'fk_pkusuario']


# class RelPuntoUsuarioMateriaCreateSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = RelPuntoUsuarioMaterial
#         fields = [
#             'pum_peso', 'pum_tipo', 'pum_fecha',
#             'pum_empresatransporte', 'fk_pkpuntousuario', 'fk_pkmateria'
#         ]
