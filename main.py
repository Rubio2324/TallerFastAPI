from fastapi import FastAPI
from contextlib import asynccontextmanager
from database import create_db_and_tables  # ¡Correcto!
import models


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Código que se ejecuta ANTES de que la app inicie
    print("Iniciando la aplicación...")
    print("Creando tablas en la base de datos si no existen...")
    create_db_and_tables()  # ¡Aquí creamos las tablas!
    print("Tablas creadas.")

    yield  # La aplicación se ejecuta aquí

    # Código que se ejecuta DESPUÉS de que la app se detenga
    print("Cerrando la aplicación...")


# Pasamos el 'lifespan' a nuestra aplicación FastAPI
app = FastAPI(lifespan=lifespan)


@app.get("/")
def read_root():
    return {"Hello": "NutriBox"}

# --- A partir de aquí, empezarás a crear tus endpoints ---
# (ej. @app.post("/usuarios/"), @app.get("/alimentos/"), etc.)