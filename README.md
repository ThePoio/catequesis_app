# Catequesis Parroquial

API y formulario web para administrar registros de catequesis. La aplicación usa FastAPI y PostgreSQL; Docker Compose levanta ambos servicios y conserva la base de datos en un volumen.

## Requisitos

- Docker Desktop con Docker Compose habilitado.
- PowerShell (Windows) o una terminal compatible con Docker Compose.

## Inicio rápido

Desde la carpeta del proyecto:

1. Crea el archivo local de configuración:

   ```powershell
   Copy-Item .env.example .env
   ```

2. Para desarrollo local, puedes dejar los valores de ejemplo. Si cambias la contraseña de PostgreSQL, actualízala también en `DATABASE_URL`. No publiques el archivo `.env`; no se debe usar la configuración de ejemplo en producción.

3. Construye e inicia la aplicación y PostgreSQL:

   ```powershell
   docker compose up --build -d
   ```

4. Carga los catálogos y usuarios de demostración:

   ```powershell
   docker compose exec app python scripts/seed.py
   ```

   El seed puede ejecutarse otra vez para crear o actualizar los datos de demostración.

5. Abre:

   - Formulario para registrar niños: <http://localhost:8000/padres/registro-nino>
   - Documentación interactiva del API: <http://localhost:8000/docs>
   - Estado del servicio: <http://localhost:8000/health>

En el formulario, inicia sesión con la cuenta de demostración de padre:

- Correo: `padre@catequesis.local`
- Contraseña: `Padre12345!`

Estas credenciales son únicamente para desarrollo y pruebas.

## Registro de padres

Para registrar una cuenta propia, usa `POST /auth/register` desde `/docs`, enviando nombre, correo, contraseña, teléfono principal y domicilio. Después inicia sesión desde el formulario con esa cuenta.

El formulario obtiene los centros y libros/grados activos del API. El registro se guarda asociado a la cuenta autenticada. La edad se calcula a partir de la fecha de nacimiento.

## Endpoints principales

| Método | Ruta | Uso |
| --- | --- | --- |
| `POST` | `/auth/register` | Crear una cuenta de padre o madre |
| `POST` | `/auth/login` | Iniciar sesión y obtener un token |
| `GET` | `/padres/opciones-registro` | Consultar centros y libros/grados activos (requiere sesión de padre) |
| `POST` | `/padres/mis-ninos` | Registrar un niño (requiere sesión de padre) |
| `GET` | `/padres/mis-ninos` | Consultar los niños de la cuenta autenticada |

El formulario web está disponible en `/padres/registro-nino`. La API documentada puede consultarse en `/docs`.

## Comandos útiles

Ver el estado de los servicios:

```powershell
docker compose ps
```

Ver los registros de la aplicación:

```powershell
docker compose logs -f app
```

Detener los servicios sin borrar los datos:

```powershell
docker compose down
```

PostgreSQL guarda sus datos en el volumen `postgres_data`, que se conserva al detener los servicios. **No uses `docker compose down -v` salvo que quieras eliminar también la base de datos.**
