# Sistema de Gestión Académica

Sistema web desarrollado con Django para la administración de instituciones educativas.

Permite gestionar usuarios, grupos, materias, profesores y alumnos mediante un sistema de roles y permisos personalizado.

---

## Características principales

### Gestión de usuarios

- Registro de usuarios.
- Inicio y cierre de sesión.
- Edición de usuarios.
- Eliminación de usuarios.
- Sistema de roles personalizado.

### Roles del sistema

#### Administradores

- Gestión completa del sistema.
- Creación y administración de grupos.
- Administración de materias.
- Gestión de usuarios y permisos.

#### Profesores

- Consulta de materias asignadas.
- Administración de alumnos por materia.
- Asignación de calificaciones.
- Gestión de representantes de materia.

#### Alumnos

- Consulta de materias inscritas.
- Visualización de calificaciones.
- Acceso controlado mediante permisos.

---

## Gestión académica

### Grupos

- Crear grupos.
- Editar grupos.
- Eliminar grupos.
- Consultar grupos.

### Materias

- Crear materias.
- Editar materias.
- Eliminar materias.
- Asignar materias a grupos.

### Profesores

- Asignación de profesores a grupos y materias.
- Eliminación de asignaciones.

### Alumnos

- Inscripción de alumnos en materias.
- Baja de alumnos.
- Consulta de alumnos por grupo.

### Calificaciones

- Registro de calificaciones.
- Consulta de desempeño académico.
- Control de acceso por permisos.

---

## Arquitectura del sistema

### Aplicaciones Django

#### accounts

Responsable de:

- Autenticación.
- Usuarios.
- Roles.
- Grupos.
- Permisos.

#### escuela

Responsable de:

- Materias.
- Grupos académicos.
- Profesores.
- Alumnos.
- Calificaciones.
- Relaciones académicas.

---

## Modelo de usuarios personalizado

El proyecto utiliza un modelo de usuario propio basado en:

```python
class AppUser(AbstractUser)
```

Tipos de usuario:

- ADM → Administrador
- PRF → Profesor
- ALU → Alumno

---

## Permisos personalizados

El sistema implementa permisos específicos para procesos académicos:

- puede_administrar
- puede_asignar_calificacion
- puede_ver_calificacion

Además se utilizan:

- Grupos de Django
- Permisos nativos de Django
- Mixins personalizados para autorización

---

## Tecnologías utilizadas

- Python 3
- Django 5
- MySQL
- HTML5
- CSS3
- Bootstrap
- JavaScript
- Git
- GitHub
- GitLab

---

## Base de datos

Entidades principales:

- Usuarios
- Grupos
- Materias
- Profesores
- Alumnos
- Calificaciones
- Permisos académicos

Relaciones implementadas mediante:

- ForeignKey
- ManyToManyField
- Restricciones de integridad

---

## Instalación

```bash
git clone https://github.com/KelleanVilchis/sistema_de_gestion_academica.git

cd sistema_de_gestion_academica

python -m venv venv

venv\Scripts\activate

pip install -r requirements.txt
```

Crear archivo `.env`

```env
SECRET_KEY=tu_secret_key

DEBUG=True

DB_ENGINE=django.db.backends.mysql
DB_NAME=sistema_academico
DB_USER=root
DB_PASSWORD=
DB_HOST=localhost
DB_PORT=3306
```

Aplicar migraciones:

```bash
python manage.py migrate
```

Crear administrador:

```bash
python manage.py createsuperuser
```

Ejecutar servidor:

```bash
python manage.py runserver
```

---

## Aprendizajes obtenidos

Durante el desarrollo de este proyecto se trabajó con:

- Arquitectura MVC/MVT de Django.
- Autenticación y autorización.
- Modelos personalizados.
- Relaciones complejas en bases de datos.
- Manejo de permisos y roles.
- Formularios avanzados.
- Vistas basadas en clases.
- Control de acceso mediante Mixins.
- Gestión de proyectos con Git.

---

## Autor

**Kellean Vilchis**

GitHub:
https://github.com/KelleanVilchis

GitLab:
https://gitlab.com/kelleanvilchis
