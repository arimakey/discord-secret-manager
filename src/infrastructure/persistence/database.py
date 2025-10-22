import os
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

# URL de conexión a la base de datos
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./credentials.db")

# Crear el motor de SQLAlchemy
if DATABASE_URL.startswith("sqlite"):  # ajustar connect_args solo para SQLite
    engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
else:
    engine = create_engine(DATABASE_URL)

# Crear una sesión
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base para los modelos
Base = declarative_base()

def get_db():
    """Obtiene una sesión de la base de datos."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()