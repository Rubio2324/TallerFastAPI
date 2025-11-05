from sqlmodel import create_engine, SQLModel, Session

# 1. Definimos la URL de la base de datos
# [cite_start]Usamos SQLite para desarrollo local [cite: 190]
sqlite_file_name = "nutribox.db"
sqlite_url = f"sqlite:///{sqlite_file_name}"

# 2. Creamos el "motor" (engine) de la base de datos
# connect_args es necesario para SQLite para evitar problemas con el multi-threading
engine = create_engine(sqlite_url, echo=True,
                       connect_args={"check_same_thread": False})


# 3. Función para crear las tablas
def create_db_and_tables():
    # SQLModel.metadata.create_all() lee todas las clases
    # que heredan de SQLModel (como Usuario, Rol, etc.)
    # y crea las tablas correspondientes en la base de datos.
    SQLModel.metadata.create_all(engine)


# 4. Función de Dependencia (Dependency)
def get_session():
    # 'with' maneja el 'commit' (si todo va bien)
    # y el 'rollback' (si hay un error) automáticamente.
    with Session(engine) as session:
        yield session