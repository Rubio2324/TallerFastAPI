from fastapi import FastAPI, Depends, HTTPException
from contextlib import asynccontextmanager
from database import create_db_and_tables, get_session, engine
import models
from sqlmodel import Session, select
# ¡Ya no importamos 'List' de typing!

# Importamos los modelos y esquemas que vamos a usar
from models import (
    Usuario, UsuarioCreate, UsuarioRead, UsuarioReadConRoles,
    Rol, TipoMembresia
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Iniciando la aplicación...")

    print("Creando tablas en la base de datos si no existen...")
    create_db_and_tables()
    print("Tablas creadas.")

    print("Verificando datos iniciales (Roles y Membresías)...")
    with Session(engine) as session:

        # --- Crear Roles ---
        if not session.exec(select(Rol).where(Rol.nombre == "ADMINISTRADOR")).first():
            print("Creando Rol: ADMINISTRADOR")
            session.add(Rol(nombre="ADMINISTRADOR"))

        if not session.exec(select(Rol).where(Rol.nombre == "PRINCIPAL")).first():
            print("Creando Rol: PRINCIPAL")
            session.add(Rol(nombre="PRINCIPAL"))  # Rol de Padre/Madre

        if not session.exec(select(Rol).where(Rol.nombre == "SECUNDARIO")).first():
            print("Creando Rol: SECUNDARIO")
            session.add(Rol(nombre="SECUNDARIO"))  # Rol de Hijo

        # --- Crear Membresías ---
        if not session.exec(select(TipoMembresia).where(TipoMembresia.nombre == "BASICO")).first():
            print("Creando Membresía: BASICO")
            session.add(TipoMembresia(nombre="BASICO", max_direcciones=0))

        if not session.exec(select(TipoMembresia).where(TipoMembresia.nombre == "ESTANDAR")).first():
            print("Creando Membresía: ESTANDAR (Límite 1 dirección)")
            session.add(TipoMembresia(nombre="ESTANDAR", max_direcciones=1))

        if not session.exec(select(TipoMembresia).where(TipoMembresia.nombre == "PREMIUM")).first():
            print("Creando Membresía: PREMIUM (Límite 3 direcciones)")
            session.add(TipoMembresia(nombre="PREMIUM", max_direcciones=3))

        session.commit()
    print("Datos iniciales verificados.")

    yield

    print("Cerrando la aplicación...")


# Pasamos el 'lifespan' a nuestra aplicación FastAPI
app = FastAPI(lifespan=lifespan)


@app.get("/")
def read_root():
    return {"Hello": "NutriBox"}


# -----------------------------------------------
# ENDPOINT PARA CREAR USUARIOS (RF1)
# -----------------------------------------------
@app.post("/usuarios/", response_model=UsuarioRead, tags=["Usuarios"])
def create_user(
        usuario_in: UsuarioCreate,
        session: Session = Depends(get_session)
):
    db_user_existente = session.exec(select(Usuario).where(Usuario.email == usuario_in.email)).first()
    if db_user_existente:
        raise HTTPException(status_code=400, detail="El email ya está registrado")

    password_hash_temporal = f"hashed_super_seguro_{usuario_in.password}"

    rol_admin = session.exec(select(Rol).where(Rol.nombre == "ADMINISTRADOR")).one()
    mem_premium = session.exec(select(TipoMembresia).where(TipoMembresia.nombre == "PREMIUM")).one()

    db_usuario = Usuario(
        nombre=usuario_in.nombre,
        apellido=usuario_in.apellido,
        email=usuario_in.email,
        password_hash=password_hash_temporal,
        rol_id=rol_admin.id,
        tipo_membresia_id=mem_premium.id
    )

    session.add(db_usuario)
    session.commit()
    session.refresh(db_usuario)

    return db_usuario


# -----------------------------------------------
# ENDPOINT PARA LEER USUARIOS (RF1)
# -----------------------------------------------
# Aquí usamos list[...] (minúscula)
@app.get("/usuarios/", response_model=list[UsuarioReadConRoles], tags=["Usuarios"])
def read_users(session: Session = Depends(get_session)):
    usuarios = session.exec(select(Usuario)).all()
    return usuarios