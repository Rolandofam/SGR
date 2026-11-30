from django.contrib import admin

from .models import (
    Material,
    PuntoAcopio,
    RelPuntoUsuario,
    RelPuntoUsuarioMaterial,
    Usuario,
)


class RelPuntoUsuarioMaterialInline(admin.TabularInline):
    model = RelPuntoUsuarioMaterial
    extra = 1


@admin.register(PuntoAcopio)
class PuntoAcopioAdmin(admin.ModelAdmin):
    list_display = ['pk_puntoacopio', 'pun_nombre',
                    'pun_direccion', 'pun_telefono']
    search_fields = ['pun_nombre', 'pun_direccion']


@admin.register(Usuario)
class UsuarioAdmin(admin.ModelAdmin):
    list_display = ['pk_usuario', 'usu_paterno',
                    'usu_materno', 'usu_nombre', 'usu_telefono']
    search_fields = ['usu_nombre', 'usu_paterno', 'usu_materno']


@admin.register(Material)
class MaterialAdmin(admin.ModelAdmin):
    list_display = ['pk_material', 'mat_tipo', 'mat_descripcion']
    search_fields = ['mat_tipo']


@admin.register(RelPuntoUsuario)
class RelPuntoUsuarioAdmin(admin.ModelAdmin):
    list_display = ['pk_puntousuario', 'fk_pkpuntoacopio',
                    'fk_pkusuario', 'rpu_fechaentrega']
    list_filter = ['rpu_fechaentrega']
    inlines = [RelPuntoUsuarioMaterialInline]


@admin.register(RelPuntoUsuarioMaterial)
class RelPuntoUsuarioMaterialAdmin(admin.ModelAdmin):
    list_display = [
        'pk_puntomaterial', 'fk_pkmaterial', 'pum_peso',
        'pum_tipo', 'pum_fecha', 'pum_empresatransporte'
    ]
    list_filter = ['pum_fecha', 'pum_tipo']
