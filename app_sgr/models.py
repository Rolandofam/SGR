from django.db import models


class PuntoAcopio(models.Model):
    """
    Modelo que representa un punto de acopio/recolección.
    """
    pk_puntoacopio = models.AutoField(primary_key=True)
    pun_nombre = models.CharField(
        max_length=200, verbose_name="Nombre del Punto de Acopio")
    pun_direccion = models.CharField(max_length=500, verbose_name="Dirección")
    pun_telefono = models.CharField(max_length=20, verbose_name="Teléfono")

    class Meta:
        db_table = 'puntoacopio'
        verbose_name = 'Punto de Acopio'
        verbose_name_plural = 'Puntos de Acopio'

    def __str__(self):
        return f"{self.pun_nombre} - {self.pun_direccion}"


class Usuario(models.Model):
    """
    Modelo que representa un usuario del sistema.
    """
    pk_usuario = models.AutoField(primary_key=True)
    usu_paterno = models.CharField(
        max_length=100, verbose_name="Apellido Paterno")
    usu_materno = models.CharField(
        max_length=100, verbose_name="Apellido Materno")
    usu_nombre = models.CharField(max_length=100, verbose_name="Nombre")
    usu_telefono = models.CharField(max_length=20, verbose_name="Teléfono")

    class Meta:
        db_table = 'usuario'
        verbose_name = 'Usuario'
        verbose_name_plural = 'Usuarios'

    def __str__(self):
        return f"{self.usu_paterno} {self.usu_materno} {self.usu_nombre}"


class Material(models.Model):
    """
    Modelo que representa un tipo de material.
    """
    pk_material = models.AutoField(primary_key=True)
    mat_tipo = models.CharField(
        max_length=100, verbose_name="Tipo de Material")
    mat_descripcion = models.TextField(
        verbose_name="Descripción", blank=True, null=True)

    class Meta:
        db_table = 'material'
        verbose_name = 'Material'
        verbose_name_plural = 'Materiales'

    def __str__(self):
        return f"{self.mat_tipo} - {self.mat_descripcion}"


class RelPuntoUsuario(models.Model):
    """
    Modelo intermedio que relaciona un Punto de Acopio con un Usuario
    y registra la fecha de entrega.
    """
    pk_puntousuario = models.AutoField(primary_key=True)
    rpu_fechaentrega = models.DateField(verbose_name="Fecha de Entrega")
    fk_pkpuntoacopio = models.ForeignKey(
        PuntoAcopio,
        on_delete=models.CASCADE,
        related_name='relaciones_punto_usuario',
        verbose_name="Punto de Acopio"
    )
    fk_pkusuario = models.ForeignKey(
        Usuario,
        on_delete=models.CASCADE,
        related_name='relaciones_usuario',
        verbose_name="Usuario"
    )

    class Meta:
        db_table = 'relpuntousuario'
        verbose_name = 'Relación Punto-Usuario'
        verbose_name_plural = 'Relaciones Punto-Usuario'

    def __str__(self):
        return f"Entrega: {self.fk_pkusuario} en {self.fk_pkpuntoacopio} - {self.rpu_fechaentrega}"


class RelPuntoUsuarioMaterial(models.Model):
    """
    Modelo que registra los detalles del material entregado en cada
    relación Punto-Usuario (peso, tipo, fecha, empresa de transporte).
    """
    pk_puntomaterial = models.AutoField(primary_key=True)
    pum_peso = models.DecimalField(
        max_digits=10, decimal_places=2,
        verbose_name="Peso (kg)"
    )
    pum_tipo = models.CharField(max_length=100, verbose_name="Tipo")
    pum_fecha = models.DateField(verbose_name="Fecha")
    pum_empresatransporte = models.CharField(
        max_length=200,
        verbose_name="Empresa de Transporte",
        blank=True, null=True
    )
    fk_pkpuntousuario = models.ForeignKey(
        RelPuntoUsuario,
        on_delete=models.CASCADE,
        related_name='materiales',
        verbose_name="Relación Punto-Usuario"
    )
    fk_pkmaterial = models.ForeignKey(
        Material,
        on_delete=models.CASCADE,
        related_name='registros_material',
        verbose_name="Material"
    )

    class Meta:
        db_table = 'relpuntousuariomaterial'
        verbose_name = 'Registro de Material'
        verbose_name_plural = 'Registros de Materiales'

    def __str__(self):
        return f"{self.fk_pkmaterial} - {self.pum_peso}kg - {self.pum_fecha}"
