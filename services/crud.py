from sqlalchemy.orm import Session
from models import models
from schemas import schemas

def get_libro_by_id(db: Session, libro_id: int):
    return db.query(models.Libro).filter(models.Libro.id_libro == libro_id).first()

def busqueda_libros(db: Session, filters: schemas.SearchFilters):
    query = db.query(models.Libro)
    if filters.titulo:
        query = query.filter(models.Libro.titulo.ilike(f"%{filters.titulo}%"))
    if filters.autor:
        query = query.join(models.Libro.autores).filter(models.Autor.nombre.ilike(f"%{filters.autor}%"))
    if filters.clasificacion:
        query = query.filter(models.Libro.clasificacion.startswith(filters.clasificacion))
    if filters.año_min:
        query = query.filter(models.Libro.año >= filters.año_min)
    if filters.año_max:
        query = query.filter(models.Libro.año <= filters.año_max)
    return query.all()

def get_available_copies(db: Session, libro_id: int):
    return db.query(models.Ejemplar).filter(
        models.Ejemplar.id_libro == libro_id,
        models.Ejemplar.estado == "Disponible"
    ).all()