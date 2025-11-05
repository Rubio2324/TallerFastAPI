from sqlmodel import Field, Relationship, SQLModel
from typing import Optional
from datetime import date, datetime
from enum import Enum


# -----------------------------------------------
# ENUMS
# -----------------------------------------------
class EstadoAlimento(str, Enum):
    ACTIVO = "ACTIVO"
    INACTIVO = "INACTIVO"


class OrigenLonchera(str, Enum):
    PREDETERMINADA = "PREDETERMINADA"
    PERSONALIZADA = "PERSONALIZADA"


class AccionHistorial(str, Enum):
    ELIMINADO = "ELIMINADO"
    RESTAURADO = "RESTAURADO"


class TipoMovimientoInventario(str, Enum):
    ENTRADA = "ENTRADA"
    SALIDA = "SALIDA"
    AJUSTE = "AJUSTE"


# -----------------------------------------------
# TABLA: Rol
# -----------------------------------------------
class Rol(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    nombre: str = Field(index=True, unique=True)

    usuarios: list["Usuario"] = Relationship(back_populates="rol")


# -----------------------------------------------
# TABLA: TipoMembresia
# -----------------------------------------------
class TipoMembresia(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    nombre: str = Field(index=True, unique=True)
    max_direcciones: int = Field(default=0)

    usuarios: list["Usuario"] = Relationship(back_populates="tipo_membresia")


# -----------------------------------------------
# TABLA: LoncheraAlimento (Tabla Puente)
# -----------------------------------------------
class LoncheraAlimento(SQLModel, table=True):
    lonchera_id: int = Field(foreign_key="lonchera.id", primary_key=True)
    alimento_id: int = Field(foreign_key="alimento.id", primary_key=True)
    cantidad: int

    lonchera: "Lonchera" = Relationship(back_populates="alimento_links")
    alimento: "Alimento" = Relationship(back_populates="lonchera_links")


# -----------------------------------------------
# TABLA: Usuario
# -----------------------------------------------
class Usuario(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    nombre: str
    apellido: str
    email: str = Field(unique=True, index=True)
    password_hash: str

    rol_id: int = Field(foreign_key="rol.id")
    rol: Rol = Relationship(back_populates="usuarios")

    tipo_membresia_id: int = Field(foreign_key="tipomembresia.id")
    tipo_membresia: TipoMembresia = Relationship(back_populates="usuarios")

    hijos: list["Hijo"] = Relationship(back_populates="usuario_principal")
    direcciones: list["Direccion"] = Relationship(back_populates="usuario_principal")


# -----------------------------------------------
# TABLA: Hijo
# -----------------------------------------------
class Hijo(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    nombre: str
    fecha_nacimiento: date

    usuario_principal_id: int = Field(foreign_key="usuario.id")
    usuario_principal: "Usuario" = Relationship(back_populates="hijos")

    loncheras: list["Lonchera"] = Relationship(back_populates="hijo")
    restricciones: list["Restriccion"] = Relationship(back_populates="hijo")
    excepciones: list["Excepcion"] = Relationship(back_populates="hijo")


# -----------------------------------------------
# TABLA: Alimento
# -----------------------------------------------
class Alimento(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    nombre: str = Field(index=True)
    tipo: str
    kcal: int
    proteinas: int
    carbohidratos: int
    estado: EstadoAlimento = Field(default=EstadoAlimento.ACTIVO)

    lonchera_links: list["LoncheraAlimento"] = Relationship(back_populates="alimento")
    historial: list["HistorialAlimento"] = Relationship(back_populates="alimento")
    inventario: Optional["Inventario"] = Relationship(back_populates="alimento")
    restricciones: list["Restriccion"] = Relationship(back_populates="alimento")
    excepciones: list["Excepcion"] = Relationship(back_populates="alimento")


# -----------------------------------------------
# TABLA: Lonchera
# -----------------------------------------------
class Lonchera(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    fecha: date
    origen: OrigenLonchera = Field(default=OrigenLonchera.PREDETERMINADA)

    hijo_id: int = Field(foreign_key="hijo.id")
    hijo: "Hijo" = Relationship(back_populates="loncheras")

    alimento_links: list["LoncheraAlimento"] = Relationship(back_populates="lonchera")


# -----------------------------------------------
# TABLA: Direccion
# -----------------------------------------------
class Direccion(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    barrio: str
    direccion: str
    casa: str

    usuario_principal_id: int = Field(foreign_key="usuario.id")
    usuario_principal: "Usuario" = Relationship(back_populates="direcciones")


# -----------------------------------------------
# TABLA: Restriccion
# -----------------------------------------------
class Restriccion(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    motivo: str

    hijo_id: int = Field(foreign_key="hijo.id")
    alimento_id: int = Field(foreign_key="alimento.id")

    hijo: "Hijo" = Relationship(back_populates="restricciones")
    alimento: "Alimento" = Relationship(back_populates="restricciones")


# -----------------------------------------------
# TABLA: Excepcion
# -----------------------------------------------
class Excepcion(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    motivo: str
    fecha: date

    hijo_id: int = Field(foreign_key="hijo.id")
    alimento_id: int = Field(foreign_key="alimento.id")

    hijo: "Hijo" = Relationship(back_populates="excepciones")
    alimento: "Alimento" = Relationship(back_populates="excepciones")


# -----------------------------------------------
# TABLA: HistorialAlimento
# -----------------------------------------------
class HistorialAlimento(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    alimento_id: int = Field(foreign_key="alimento.id")
    fecha_evento: datetime = Field(default_factory=datetime.utcnow)
    accion: AccionHistorial
    motivo: Optional[str] = None
    actualizado_por: str

    alimento: "Alimento" = Relationship(back_populates="historial")


# -----------------------------------------------
# TABLA: Inventario
# -----------------------------------------------
class Inventario(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    alimento_id: int = Field(foreign_key="alimento.id", unique=True)
    stock_actual: int
    stock_min: int
    stock_max: int

    alimento: "Alimento" = Relationship(back_populates="inventario")
    movimientos: list["InventarioMovimiento"] = Relationship(back_populates="inventario")


# -----------------------------------------------
# TABLA: InventarioMovimiento
# -----------------------------------------------
class InventarioMovimiento(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    inventario_id: int = Field(foreign_key="inventario.id")
    tipo: TipoMovimientoInventario
    cantidad: int
    motivo: str
    creado_por: str
    creado_en: datetime = Field(default_factory=datetime.utcnow)

    inventario: "Inventario" = Relationship(back_populates="movimientos")


# -----------------------------------------------
# ESQUEMAS (Schemas) PARA LA API
# (Estos NO son tablas, son solo para FastAPI)
# -----------------------------------------------

# --- Esquemas de Rol (NUEVOS) ---
# Un esquema simple para LEER un Rol
class RolRead(SQLModel):
    id: int
    nombre: str


# --- Esquemas de Membresía (NUEVOS) ---
# Un esquema simple para LEER una Membresía
class TipoMembresiaRead(SQLModel):
    id: int
    nombre: str
    max_direcciones: int


# --- Esquemas de Usuario ---

class UsuarioBase(SQLModel):
    nombre: str
    apellido: str
    email: str = Field(unique=True, index=True)


class UsuarioCreate(UsuarioBase):
    password: str


class UsuarioRead(UsuarioBase):
    id: int


# --- Esquema de Usuario con Relaciones (CORREGIDO) ---
# Ahora usa RolRead y TipoMembresiaRead
# para EVITAR el bucle infinito.
class UsuarioReadConRoles(UsuarioRead):
    rol: RolRead  # <--- CORREGIDO
    tipo_membresia: TipoMembresiaRead  # <--- CORREGIDO