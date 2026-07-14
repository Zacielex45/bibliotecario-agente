from pydantic import BaseModel
from typing import List, Optional
from datetime import date

class AutorBase(BaseModel):
    nombre: str

class Autor(AutorBase):
    id: int
    class Config:
        from_attributes = True

class EjemplarBase(BaseModel):
    num_copia: int
    estado: str
    signatura: str
    edificio: str
    seccion: str
    pasillo: str
    estanteria: str
    balda: str

class Ejemplar(EjemplarBase):
    id_ejemplar: int
    class Config:
        from_attributes = True

class LibroBase(BaseModel):
    codigo_interno: str
    clasificacion: str
    titulo: str
    contenido: Optional[str] = None
    año: Optional[int] = None
    total_ejemplares: int
    portada: Optional[str] = None

class Libro(LibroBase):
    id_libro: int
    autores: List[Autor] = []
    ejemplares: List[Ejemplar] = []
    class Config:
        from_attributes = True

# Filtros de búsqueda
class SearchFilters(BaseModel):
    titulo: Optional[str] = None
    autor: Optional[str] = None
    clasificacion: Optional[str] = None
    año_min: Optional[int] = None
    año_max: Optional[int] = None

# Pregunta en lenguaje natural
class preguntaRequest(BaseModel):
    question: str

class preguntaResponse(BaseModel):
    respuesta: str
    libros: List[Libro]