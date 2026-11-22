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
