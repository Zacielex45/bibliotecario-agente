from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.exc import DisconnectionError
from config.configuraciones import settings
import logging

logger = logging.getLogger(__name__)

# Configuración del engine con pooling explícito
engine = create_engine(
    settings.DATABASE_URL,
    pool_size=settings.DB_POOL_SIZE,
    max_overflow=settings.DB_MAX_OVERFLOW,
    pool_timeout=settings.DB_POOL_TIMEOUT,
    pool_recycle=settings.DB_POOL_RECYCLE,
    pool_pre_ping=settings.DB_POOL_PRE_PING,  # Verifica la conexión antes de usarla
    pool_use_lifo=True,  # Reutiliza conexiones recientes (mejor rendimiento)
    echo_pool=False,     # Ponlo en True solo para depuración (logs de pool)
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
    expire_on_commit=False  # ← ESTO ES CLAVE
)

# (Opcional) Escuchar eventos de desconexión para logs
@event.listens_for(engine, "checkout")
def receive_checkout(dbapi_conn, connection_record, connection_proxy):
    """Se dispara cada vez que se toma una conexión del pool."""
    logger.debug("Conexión tomada del pool")

@event.listens_for(engine, "checkin")
def receive_checkin(dbapi_conn, connection_record):
    """Se dispara cuando la conexión vuelve al pool."""
    logger.debug("Conexión devuelta al pool")

# Sesiones
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

# Dependencia para FastAPI (mantiene la sesión por request)
def get_db():
    db = SessionLocal()
    try:
        yield db
    except Exception as e:
        db.rollback()  # Asegura rollback si algo falla
        logger.error(f"Error en sesión BD: {e}")
        raise
    finally:
        db.close()  # Devuelve la conexión al pool