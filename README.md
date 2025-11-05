# 🍏 Proyecto NutriBox: API de Loncheras Escolares

Este repositorio contiene el código fuente del backend (API) para **NutriBox**, una plataforma web para la gestión y personalización de loncheras escolares. El proyecto está siendo desarrollado como parte del Proyecto Integrador de la Facultad de Ingeniería de la Universidad Católica de Colombia.

## 📄 Descripción del Proyecto

El objetivo principal de NutriBox es ofrecer una solución tecnológica que optimiza el tiempo de los padres y promueve hábitos alimenticios saludables en los niños, permitiendo la personalización de loncheras según las necesidades nutricionales y restricciones de cada niño.

## 🛠️ Stack Tecnológico

Este backend está construido con las siguientes tecnologías:

* **Python 3.10+**
* **FastAPI**: Para la creación de la API web de alto rendimiento.
* **SQLModel**: Como ORM (SQLAlchemy) y para la validación de datos (Pydantic) en una sola biblioteca.
* **SQLite**: Como base de datos ligera para el entorno de desarrollo local.
* **Uvicorn**: Como servidor ASGI para ejecutar la aplicación.

---

## 🚀 Puesta en Marcha (Desarrollo Local)

Para ejecutar este proyecto en tu máquina local, sigue estos pasos.

### 1. Prerrequisitos

* Tener **Python 3.10** o una versión superior instalada.
* Tener `pip` (el gestor de paquetes de Python) actualizado.

### 2. Crear y Activar Entorno Virtual

Es una buena práctica aislar las dependencias del proyecto en un entorno virtual.

```bash
# 1. Crear el entorno virtual (puedes llamarlo .venv)
python -m venv .venv

# 2. Activar el entorno
# En Windows (Git Bash o CMD):
.venv\Scripts\activate

# En macOS / Linux:
source .venv/bin/activate

#Intalar Depenecias

pip install -r requirements.txt

#Ejecutar la Aplicación

uvicorn main:app --reload

---

### 📚 Documentación Interactiva de la API

Una vez que el servidor esté en ejecución, puedes acceder a la documentación interactiva (Swagger UI) generada automáticamente por FastAPI. Esta es la mejor herramienta para probar y entender los endpoints.

Abre tu navegador y ve a: http://127.0.0.1:8000/docs

### 🗂️ Endpoints Principales Implementados
Actualmente, la API cuenta con los siguientes grupos de endpoints:

Usuarios (/usuarios/)
POST /usuarios/: Crea un nuevo usuario (por defecto, un Administrador).

GET /usuarios/: Lista todos los usuarios con sus roles y membresías.

Alimentos (/alimentos/)
POST /alimentos/: Añade un nuevo alimento al catálogo.

GET /alimentos/: Lista todos los alimentos disponibles.

GET /alimentos/{alimento_id}: Obtiene un alimento específico por su ID.

PATCH /alimentos/{alimento_id}: Actualiza parcialmente un alimento.

DELETE /alimentos/{alimento_id}: Realiza un borrado lógico (marca como "INACTIVO").

Loncheras y Pedidos (/loncheras/)
POST /loncheras/: Crea una nueva lonchera (un "pedido") para un hijo, especificando los alimentos y sus cantidades.

GET /loncheras/: Lista todas las loncheras creadas con sus alimentos.

GET /loncheras/{lonchera_id}: Obtiene una lonchera específica con sus alimentos.

DELETE /loncheras/{lonchera_id}: Elimina una lonchera y sus alimentos asociados.

---

### 👨‍💻 Autores
Este proyecto es desarrollado por:

Luis David Rubio Ramírez

Universidad Católica de Colombia Facultad de Ingeniería Programa de Ingeniería de Sistemas y Computación Bogotá D.C - 2025





