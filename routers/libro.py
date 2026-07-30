from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database.db import get_db
from services import crud
from schemas import schemas
from typing import List

router = APIRouter(prefix="/books", tags=["books"])

# ============================================
# 1. PRIMERO: Rutas fijas (sin parámetros en URL)
# ============================================

@router.get("/busqueda", response_model=List[schemas.Libro])
def search_books(filters: schemas.SearchFilters = Depends(), db: Session = Depends(get_db)):
    """
    Buscar libros con filtros opcionales.
    Ejemplo: /books/busqueda?titulo=Java&año_min=2010
    """
    return crud.busqueda_libros(db, filters)

# ============================================
# 2. DESPUÉS: Rutas con parámetros dinámicos
# ============================================

@router.get("/{libro_id}/disponibilidad", response_model=List[schemas.Ejemplar])
def get_availability(libro_id: int, db: Session = Depends(get_db)):
    """
    Ver disponibilidad de ejemplares de un libro específico.
    Ejemplo: /books/1/disponibilidad
    """
    # Verificar que el libro existe
    libro = crud.get_libro_by_id(db, libro_id)
    if not libro:
        raise HTTPException(404, "Libro no encontrado")
    return crud.get_available_copies(db, libro_id)

@router.get("/{libro_id}", response_model=schemas.Libro)
def get_book(libro_id: int, db: Session = Depends(get_db)):
    """
    Obtener detalles de un libro específico por su ID.
    Ejemplo: /books/1
    """
    libro = crud.get_libro_by_id(db, libro_id)
    if not libro:
        raise HTTPException(404, "Libro no encontrado")
    return libro