# SISTEMA DE GESTIÓN DE RESIDUOS RECICLABLES

<h2 style="text-transform:uppercase;">1. Descripción del problema</h2>
<p style="text-align: justify;">Una organización ambiental necesita controlar la recolección de materiales reciclables como papel, plástico, vidrio y cartón en diferentes puntos de acopio. Actualmente, los registros se realizan manualmente.</p>

## 1.1 OBJETIVO
<ul>
    <li>Registrar puntos de acopio y tipos de materiales reciclables.</li>
    <li>Registrar entregas de materiales, indicando peso, fecha y responsable.</li>
    <li>Consultar las cantidades recolectadas por material o punto de acopio.</li>
    <li>Gestionar el estado de los materiales recolectados y su posterior retiro.</li>
    <li>Obtener reportes de la cantidad total de materiales reciclados durante un periodo.</li>
</ul>

## 2 INTEGRANTES DEL PROYECTO

|N.º                         |PATERNO                     |MATERNO      |NOMBRE(S)   |
|----------------------------|----------------------------|-------------|------------|
|1                           |Aruquipa                    |Mamani       |Rolando Freddy|
|2                           |Calle                       |Argana       |Yamil Rodrigo|
|3                           |Calle                       |Chavez       |Alexander   |
|4                           |Cruz                        |Parra        |Boris Andrés|
|5                           |Gomez                       |Jimenez      |Carolina    |

## 3 INSTALACION DEL POSTGRESQL
- Descargue el PostgreSQL 18.7 de [aqui](https://www.enterprisedb.com/downloads/postgres-postgresql-downloads) y sigue los pasos del instalador.

## 4 CONEXION A LA BASE DE DATOS
Modifica la conexion al PostgreSQL en el archivo **settings.py**.
``` python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': '[BASE_DATOS]',
        'USER': '[USUARIO]',
        'PASSWORD': '[CONTRASEÑA]',
        'HOST': '[IP_SERVIDOR]',
        'PORT': '[PUERTO]',
    }
}
```
## 4 INTALACION DEL ENTORNO VIRTUAL
- Abre dentro del proyecto la consola de windows **CMD**.
- Ejecuta el archivo **entorno.bat** y sigue los pasos.
