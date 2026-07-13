# 🎾 PadelBracket

PadelBracket es una aplicación web desarrollada como Proyecto Final del ciclo de Desarrollo de Aplicaciones Web (DAW).

Su objetivo es facilitar la gestión de torneos amateur de pádel, permitiendo a organizadores y jugadores gestionar inscripciones, parejas, partidos y cuadros de competición desde una única plataforma.

---

## Características principales

- Registro e inicio de sesión de usuarios.
- Gestión de roles (jugador y organizador).
- Creación de parejas de jugadores.
- Inscripción de parejas en torneos.
- Creación y gestión de torneos.
- Generación automática de cuadros eliminatorios.
- Gestión de resultados de los partidos.
- Avance automático de ganadores a la siguiente ronda.
- Consulta pública de torneos y resultados.

---

## Tecnologías utilizadas

### Backend
- Python
- Django

### Base de datos
- MySQL

### Frontend
- HTML
- CSS
- JavaScript

### Herramientas
- Visual Studio Code
- MySQL Workbench
- Git
- GitHub

---

## Estructura del proyecto

```text
Projecto_Django/
│
├── config/
├── users/
├── clubs/
├── tournaments/
├── templates/
├── static/
├── manage.py
└── requirements.txt
```

---

## Instalación

### 1. Clonar el repositorio

```bash
git clone https://github.com/faliideusto/PadelBracket.git
cd PadelBracket
```

### 2. Crear entorno virtual

```bash
python -m venv venv
```

### 3. Activar entorno virtual

Windows:

```bash
venv\Scripts\activate
```

Linux / macOS:

```bash
source venv/bin/activate
```

### 4. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 5. Configurar la base de datos MySQL

Crear una base de datos y actualizar la configuración en:

```python
config/settings.py
```

### 6. Aplicar migraciones

```bash
python manage.py migrate
```

### 7. Ejecutar el servidor

```bash
python manage.py runserver
```

La aplicación estará disponible en:

```text
http://127.0.0.1:8000/
```

---

## Funcionalidades por rol

### Jugador

- Registrarse e iniciar sesión.
- Crear parejas.
- Inscribirse en torneos.
- Consultar torneos y partidos.

### Organizador

- Crear torneos.
- Editar torneos.
- Gestionar inscripciones.
- Generar cuadros eliminatorios.
- Registrar resultados.

### Visitante

- Consultar torneos.
- Consultar partidos.
- Consultar resultados.

---

## Mejoras futuras

- Sistema de invitaciones para parejas.
- Fases de grupos.
- Ligas y rankings.
- Estadísticas de jugadores.
- Mejoras visuales del cuadro de competición.
- Despliegue en producción.

---

## Autor

**Rafael Deusto**

Proyecto Final DAW — 2025