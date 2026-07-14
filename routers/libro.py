from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database.db import get_db
from services import crud
from schemas import schemas
from typing import List

router = APIRouter(prefix="/books", tags=["books"])

@router.get("/busqueda", response_model=List[schemas.Libro])
def search_books(filters: schemas.SearchFilters = Depends(), db: Session = Depends(get_db)):
    return crud.busqueda_libros(db, filters)

@router.get("/{libro_id}", response_model=schemas.Libro)
def get_book(libro_id: int, db: Session = Depends(get_db)):
    libro = crud.get_libro_by_id(db, libro_id)
    if not libro:
        raise HTTPException(404, "Libro no encontrado")
    return libro

@router.get("/{libro_id}/disponibilidad", response_model=List[schemas.Ejemplar])
def get_availability(libro_id: int, db: Session = Depends(get_db)):
    return crud.get_available_copies(db, libro_id)