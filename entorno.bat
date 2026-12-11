echo [INFO] Creando entorno virtual
python -m venv .venv
echo [INFO] Activando el entorno virtual
call ".venv\Scripts\activate.bat"
echo [INFO] Actualizando el pip
python -m pip install --upgrade pip setuptools wheel
echo [INFO] Instalando los paquetes
pip install -r requerimientos.txt
echo [INFO] Creando los archivos para la migracion
python manage.py makemigrations
echo [INFO] Ejecutando la migracion
python manage.py migrate
cls
echo [ALERT] INSERTA LOS DATOS A LA BASE DE DATOS.
echo [ALERT] QUE SE ENCUENTRA EN EL ARCHIVO sgr_Schema.sql
echo [ALERT] DESPUES DE INSERTAR LOS DATOS PRECIONA LA TECLA ENTER.
pause
echo [INFO] Creando el SUPERUSUARIO
python manage.py createsuperuser
echo [INFO] ejecutando la aplicacion
python manage.py runserver
