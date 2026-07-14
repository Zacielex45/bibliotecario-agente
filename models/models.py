from sqlalchemy import Column, Integer, String, Text, ForeignKey, Enum, Date, DateTime
from sqlalchemy.orm import relationship
from database.db import Base
from datetime import datetime

class Libro(Base):
    __tablename__ = "libros"
    id_libro = Column(Integer, primary_key=True, autoincrement=True)
    codigo_interno = Column(String(20), nullable=False)
    clasificacion = Column(String(15), nullable=False)
    titulo = Column(String(500), nullable=False)
    contenido = Column(Text)
    año = Column(Integer)
    total_ejemplares = Column(Integer, nullable=False)
    portada = Column(String(255))
    created_at = Column(DateTime, default=datetime.now)

    ejemplares = relationship("Ejemplar", back_populates="libro")
    autores = relationship("Autor", secondary="libro_autor")

class Autor(Base):
    __tablename__ = "autores"
    id = Column(Integer, primary_key=True)
    nombre = Column(String(300), nullable=False)

class LibroAutor(Base):
    __tablename__ = "libro_autor"
    libro_id = Column(Integer, ForeignKey("libros.id_libro"), primary_key=True)
    autor_id = Column(Integer, ForeignKey("autores.id"), primary_key=True)

class Ejemplar(Base):
    __tablename__ = "ejemplares"
    id_ejemplar = Column(Integer, primary_key=True)
    id_libro = Column(Integer, ForeignKey("libros.id_libro"))
    num_copia = Column(Integer, nullable=False)
    estado = Column(Enum("Disponible","Prestado","Extraviado","En reparación","Reservado"), default="Disponible")
    fecha_devolucion = Column(Date, nullable=True)
    signatura = Column(String(100), nullable=False)
    edificio = Column(String(50), default="CIA 01")
    seccion = Column(String(100), default="General")
    pasillo = Column(String(50), default="A")
    estanteria = Column(String(50), nullable=False)
    balda = Column(String(50), nullable=False)

    libro = relationship("Libro", back_populates="ejemplares")