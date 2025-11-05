from sqlmodel import Field, Relationship, SQLModel
from typing import Optional
from datetime import date, datetime
from enum import Enum


# -----------------------------------------------
# ENUMS (Basados en el Diagrama de Clases )
# -----------------------------------------------
# Usar Enums hace el código más legible y seguro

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
# Modelo para la tabla 'Rol'
# -----------------------------------------------
class Rol(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    nombre: str = Field(index=True, unique=True)  # "ADMIN", "PRINCIPAL", "SECUNDARIO"

    usuarios: list["Usuario"] = Relationship(back_populates="rol")


# -----------------------------------------------
# Modelo para la tabla 'TipoMembresia'
# -----------------------------------------------
class TipoMembresia(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    nombre: str = Field(index=True, unique=True)  # "BASICO", "ESTANDAR", "PREMIUM"
    max_direcciones: int = Field(default=0)  # Límite de direcciones [cite: 186, 224]

    usuarios: list["Usuario"] = Relationship(back_populates="tipo_membresia")


# -----------------------------------------------
# Modelo de 'LoncheraAlimento' (Tabla Puente)
# -----------------------------------------------
# Esta tabla conecta Loncheras y Alimentos (relación N:M) [cite: 186]
# y almacena la cantidad de cada alimento.
class LoncheraAlimento(SQLModel, table=True):
    lonchera_id: int = Field(foreign_key="lonchera.id", primary_key=True)
    alimento_id: int = Field(foreign_key="alimento.id", primary_key=True)

    cantidad: int  # Ej: 1 (unidad), 100 (gramos), etc.

    lonchera: "Lonchera" = Relationship(back_populates="alimento_links")
    alimento: "Alimento" = Relationship(back_populates="lonchera_links")


# -----------------------------------------------
# Modelo para la tabla 'Usuario'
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

    # --- NUEVAS RELACIONES AÑADIDAS ---
    # Un Usuario Principal (Padre) puede tener muchos Hijos [cite: 186]
    hijos: list["Hijo"] = Relationship(back_populates="usuario_principal")

    # Un Usuario Principal puede tener varias Direcciones [cite: 186]
    direcciones: list["Direccion"] = Relationship(back_populates="usuario_principal")


# -----------------------------------------------
# Modelo para la tabla 'Hijo'
# -----------------------------------------------
# Representa a los usuarios secundarios [cite: 186, 209]
class Hijo(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    nombre: str
    fecha_nacimiento: date

    # Relación con el padre/madre (Usuario Principal)
    usuario_principal_id: int = Field(foreign_key="usuario.id")
    usuario_principal: "Usuario" = Relationship(back_populates="hijos")

    # Relaciones inversas (lo que "le pertenece" a un hijo)
    loncheras: list["Lonchera"] = Relationship(back_populates="hijo")
    restricciones: list["Restriccion"] = Relationship(back_populates="hijo")
    excepciones: list["Excepcion"] = Relationship(back_populates="hijo")


# -----------------------------------------------
# Modelo para la tabla 'Alimento'
# -----------------------------------------------
# Catálogo de alimentos con su info nutricional [cite: 186, 206]
class Alimento(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    nombre: str = Field(index=True)
    tipo: str  # "Fruta", "Proteína", "Bebida", etc.
    kcal: int
    proteinas: int
    carbohidratos: int
    estado: EstadoAlimento = Field(default=EstadoAlimento.ACTIVO)  #

    # --- NUEVAS RELACIONES AÑADIDAS ---
    # Relación con la tabla puente LoncheraAlimento
    lonchera_links: list["LoncheraAlimento"] = Relationship(back_populates="alimento")

    # Relaciones con otras tablas del DER
    historial: list["HistorialAlimento"] = Relationship(back_populates="alimento")
    inventario: Optional["Inventario"] = Relationship(back_populates="alimento")
    restricciones: list["Restriccion"] = Relationship(back_populates="alimento")
    excepciones: list["Excepcion"] = Relationship(back_populates="alimento")


# -----------------------------------------------
# Modelo para la tabla 'Lonchera'
# -----------------------------------------------
# Agrupa alimentos para un hijo en una fecha [cite: 186, 207]
class Lonchera(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    fecha: date
    origen: OrigenLonchera = Field(default=OrigenLonchera.PREDETERMINADA)  #

    # Relación con el hijo al que pertenece
    hijo_id: int = Field(foreign_key="hijo.id")
    hijo: "Hijo" = Relationship(back_populates="loncheras")

    # Relación con la tabla puente LoncheraAlimento
    alimento_links: list["LoncheraAlimento"] = Relationship(back_populates="lonchera")


# -----------------------------------------------
# Modelo para la tabla 'Direccion'
# -----------------------------------------------
class Direccion(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    barrio: str
    direccion: str
    casa: str  # (Apto, casa, etc.)

    # Relación con el usuario principal [cite: 186]
    usuario_principal_id: int = Field(foreign_key="usuario.id")
    usuario_principal: "Usuario" = Relationship(back_populates="direcciones")


# -----------------------------------------------
# Modelo para la tabla 'Restriccion'
# -----------------------------------------------
# Alergias o restricciones alimentarias [cite: 186, 208]
class Restriccion(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    motivo: str  # "Alergia al maní", "Intolerante a la lactosa"

    hijo_id: int = Field(foreign_key="hijo.id")
    alimento_id: int = Field(foreign_key="alimento.id")

    hijo: "Hijo" = Relationship(back_populates="restricciones")
    alimento: "Alimento" = Relationship(back_populates="restricciones")


# -----------------------------------------------
# Modelo para la tabla 'Excepcion'
# -----------------------------------------------
# Excepciones puntuales a las restricciones [cite: 186, 208]
class Excepcion(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    motivo: str  # "Permitido por médico esta semana"
    fecha: date

    hijo_id: int = Field(foreign_key="hijo.id")
    alimento_id: int = Field(foreign_key="alimento.id")

    hijo: "Hijo" = Relationship(back_populates="excepciones")
    alimento: "Alimento" = Relationship(back_populates="excepciones")


# -----------------------------------------------
# Modelo para la tabla 'HistorialAlimento'
# -----------------------------------------------
# Auditoría de eliminados/restaurados [cite: 186, 211]
class HistorialAlimento(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    alimento_id: int = Field(foreign_key="alimento.id")
    fecha_evento: datetime = Field(default_factory=datetime.utcnow)
    accion: AccionHistorial  # ELIMINADO o RESTAURADO
    motivo: Optional[str] = None
    actualizado_por: str  # email o ID del admin

    alimento: "Alimento" = Relationship(back_populates="historial")


# -----------------------------------------------
# Modelo para la tabla 'Inventario'
# -----------------------------------------------
class Inventario(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    # Relación 1 a 1 con Alimento
    alimento_id: int = Field(foreign_key="alimento.id", unique=True)
    stock_actual: int
    stock_min: int
    stock_max: int

    alimento: "Alimento" = Relationship(back_populates="inventario")
    movimientos: list["InventarioMovimiento"] = Relationship(back_populates="inventario")


# -----------------------------------------------
# Modelo para la tabla 'InventarioMovimiento'
# -----------------------------------------------
class InventarioMovimiento(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    inventario_id: int = Field(foreign_key="inventario.id")
    tipo: TipoMovimientoInventario  # ENTRADA, SALIDA, AJUSTE
    cantidad: int
    motivo: str
    creado_por: str  # ID o email del admin
    creado_en: datetime = Field(default_factory=datetime.utcnow)

    inventario: "Inventario" = Relationship(back_populates="movimientos")