from fastapi import FastAPI, Depends, HTTPException, status
from contextlib import asynccontextmanager
from database import create_db_and_tables, get_session, engine
import models
from sqlmodel import Session, select
from datetime import date

# Importamos TODOS los modelos y schemas que vamos a usar
from models import (
    # Modelos de Tablas
    Usuario, Rol, TipoMembresia, Alimento, Lonchera, Hijo, LoncheraAlimento,
    EstadoAlimento, OrigenLonchera,

    # Schemas de Usuario
    UsuarioCreate, UsuarioRead, UsuarioReadConRoles, RolRead, TipoMembresiaRead,

    # Schemas de Alimento (Nuevos)
    AlimentoCreate, AlimentoRead, AlimentoUpdate,

    # Schemas de Lonchera (Nuevos)
    LoncheraCreate, LoncheraRead, LoncheraReadConAlimentos, LoncheraAlimentoRead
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
            session.add(Rol(nombre="ADMINISTRADOR"))
        if not session.exec(select(Rol).where(Rol.nombre == "PRINCIPAL")).first():
            session.add(Rol(nombre="PRINCIPAL"))
        if not session.exec(select(Rol).where(Rol.nombre == "SECUNDARIO")).first():
            session.add(Rol(nombre="SECUNDARIO"))

        # --- Crear Membresías ---
        if not session.exec(select(TipoMembresia).where(TipoMembresia.nombre == "BASICO")).first():
            session.add(TipoMembresia(nombre="BASICO", max_direcciones=0))
        if not session.exec(select(TipoMembresia).where(TipoMembresia.nombre == "ESTANDAR")).first():
            session.add(TipoMembresia(nombre="ESTANDAR", max_direcciones=1))
        if not session.exec(select(TipoMembresia).where(TipoMembresia.nombre == "PREMIUM")).first():
            session.add(TipoMembresia(nombre="PREMIUM", max_direcciones=3))

        session.commit()
    print("Datos iniciales verificados.")

    yield

    print("Cerrando la aplicación...")


# --- Creación de la App ---
app = FastAPI(lifespan=lifespan)


# --- Endpoint Raíz ---
@app.get("/")
def read_root():
    return {"Hello": "NutriBox"}


# -----------------------------------------------
# ENDPOINTS DE USUARIOS
# -----------------------------------------------
@app.post("/usuarios/", response_model=UsuarioRead, tags=["Usuarios"])
def create_user(
        usuario_in: UsuarioCreate,
        session: Session = Depends(get_session)
):
    db_user_existente = session.exec(select(Usuario).where(Usuario.email == usuario_in.email)).first()
    if db_user_existente:
        raise HTTPException(status_code=400, detail="El email ya está registrado")

    # --- PENDIENTE: HASHING DE CONTRASEÑA ---
    password_hash_temporal = f"hashed_super_seguro_{usuario_in.password}"

    rol_admin = session.exec(select(Rol).where(Rol.nombre == "ADMINISTRADOR")).one()
    mem_premium = session.exec(select(TipoMembresia).where(TipoMembresia.nombre == "PREMIUM")).one()

    db_usuario = Usuario(
        nombre=usuario_in.nombre,
        apellido=usuario_in.apellido,
        email=usuario_in.email,
        password_hash=password_hash_temporal,
        rol_id=rol_admin.id,
        tipo_membresia_id=mem_premium.id,
    )

    session.add(db_usuario)
    session.commit()
    session.refresh(db_usuario)
    return db_usuario


@app.get("/usuarios/", response_model=list[UsuarioReadConRoles], tags=["Usuarios"])
def read_users(session: Session = Depends(get_session)):
    usuarios = session.exec(select(Usuario)).all()
    return usuarios


# -----------------------------------------------
# ENDPOINTS DE ALIMENTOS (NUEVO)
# -----------------------------------------------

@app.post("/alimentos/", response_model=AlimentoRead, tags=["Alimentos"])
def create_alimento(
        alimento_in: AlimentoCreate,
        session: Session = Depends(get_session)
):
    # Comprobamos si ya existe
    alimento_existente = session.exec(select(Alimento).where(Alimento.nombre == alimento_in.nombre)).first()
    if alimento_existente:
        raise HTTPException(status_code=400, detail="Un alimento con este nombre ya existe")

    # Creamos el objeto de la base de datos
    # model_validate() es la forma moderna de Pydantic de crear un modelo desde otro
    db_alimento = Alimento.model_validate(alimento_in)

    session.add(db_alimento)
    session.commit()
    session.refresh(db_alimento)

    return db_alimento


@app.get("/alimentos/", response_model=list[AlimentoRead], tags=["Alimentos"])
def read_alimentos(session: Session = Depends(get_session)):
    alimentos = session.exec(select(Alimento)).all()
    return alimentos


@app.get("/alimentos/{alimento_id}", response_model=AlimentoRead, tags=["Alimentos"])
def read_alimento(alimento_id: int, session: Session = Depends(get_session)):
    alimento = session.get(Alimento, alimento_id)
    if not alimento:
        raise HTTPException(status_code=404, detail="Alimento no encontrado")
    return alimento


@app.patch("/alimentos/{alimento_id}", response_model=AlimentoRead, tags=["Alimentos"])
def update_alimento(
        alimento_id: int,
        alimento_in: AlimentoUpdate,
        session: Session = Depends(get_session)
):
    db_alimento = session.get(Alimento, alimento_id)
    if not db_alimento:
        raise HTTPException(status_code=404, detail="Alimento no encontrado")

    # Obtenemos los datos del schema de entrada
    # exclude_unset=True ignora los campos que no se enviaron (los que son None)
    alimento_data = alimento_in.model_dump(exclude_unset=True)

    # Actualizamos el objeto de la BD
    for key, value in alimento_data.items():
        setattr(db_alimento, key, value)

    session.add(db_alimento)
    session.commit()
    session.refresh(db_alimento)

    return db_alimento


@app.delete("/alimentos/{alimento_id}", tags=["Alimentos"])
def delete_alimento(alimento_id: int, session: Session = Depends(get_session)):
    db_alimento = session.get(Alimento, alimento_id)
    if not db_alimento:
        raise HTTPException(status_code=404, detail="Alimento no encontrado")

    # Borrado lógico: cambiamos el estado a INACTIVO
    db_alimento.estado = EstadoAlimento.INACTIVO
    session.add(db_alimento)
    session.commit()

    return {"mensaje": f"Alimento '{db_alimento.nombre}' marcado como inactivo"}


# -----------------------------------------------
# ENDPOINTS DE LONCHERAS / PEDIDOS (NUEVO)
# -----------------------------------------------

@app.post("/loncheras/", response_model=LoncheraRead, tags=["Loncheras y Pedidos"])
def create_lonchera_pedido(
        lonchera_in: LoncheraCreate,
        session: Session = Depends(get_session)
):
    # 1. Validamos que el hijo exista
    hijo = session.get(Hijo, lonchera_in.hijo_id)
    if not hijo:
        raise HTTPException(status_code=404, detail=f"Hijo con id {lonchera_in.hijo_id} no encontrado")

    # 2. Creamos la Lonchera (el "pedido")
    db_lonchera = Lonchera(
        fecha=lonchera_in.fecha,
        origen=lonchera_in.origen,
        hijo_id=lonchera_in.hijo_id
    )

    session.add(db_lonchera)
    session.commit()
    session.refresh(db_lonchera)  # Para obtener el db_lonchera.id

    # 3. Creamos los links (LoncheraAlimento)
    for item in lonchera_in.alimentos:
        # Validamos que el alimento exista
        alimento = session.get(Alimento, item.alimento_id)
        if not alimento:
            session.rollback()  # Revertimos la creación de la lonchera
            raise HTTPException(status_code=404, detail=f"Alimento con id {item.alimento_id} no encontrado")

        # (Aquí iría la lógica de restricciones y stock)

        # Creamos el link
        link = LoncheraAlimento(
            lonchera_id=db_lonchera.id,
            alimento_id=item.alimento_id,
            cantidad=item.cantidad
        )
        session.add(link)

    session.commit()
    session.refresh(db_lonchera)

    # Devolvemos la lonchera creada (sin la lista de alimentos)
    return db_lonchera


@app.get("/loncheras/", response_model=list[LoncheraReadConAlimentos], tags=["Loncheras y Pedidos"])
def read_loncheras(session: Session = Depends(get_session)):
    """
    Obtiene todas las loncheras con sus alimentos.

    NOTA: SQLModel es lo suficientemente inteligente para cargar
    los 'alimento_links' y, dentro de ellos, el 'alimento'
    porque los definimos en los schemas de respuesta.
    """
    loncheras = session.exec(select(Lonchera)).all()
    return loncheras


@app.get("/loncheras/{lonchera_id}", response_model=LoncheraReadConAlimentos, tags=["Loncheras y Pedidos"])
def read_lonchera(lonchera_id: int, session: Session = Depends(get_session)):
    lonchera = session.get(Lonchera, lonchera_id)
    if not lonchera:
        raise HTTPException(status_code=404, detail="Lonchera no encontrada")
    return lonchera


@app.delete("/loncheras/{lonchera_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Loncheras y Pedidos"])
def delete_lonchera(lonchera_id: int, session: Session = Depends(get_session)):
    # 1. Borrar los links (LoncheraAlimento)
    # Si no hacemos esto, la base de datos dará error de Foreign Key
    links = session.exec(select(LoncheraAlimento).where(LoncheraAlimento.lonchera_id == lonchera_id)).all()
    for link in links:
        session.delete(link)

    # 2. Borrar la lonchera
    lonchera = session.get(Lonchera, lonchera_id)
    if not lonchera:
        session.rollback()  # Revertimos el borrado de links
        raise HTTPException(status_code=404, detail="Lonchera no encontrada")

    session.delete(lonchera)
    session.commit()

    # status_code 204 no debe devolver contenido
    return None