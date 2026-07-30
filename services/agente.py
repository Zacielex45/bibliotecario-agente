from util.embeddings import embedding_index
from services.crud import get_libro_by_id, get_available_copies
from database.db import SessionLocal
from schemas import schemas
from typing import Dict
from sqlalchemy.orm import joinedload
from models.models import Libro

def normalize_question(question: str) -> str:
    return question.lower().strip()

def pregunta_ask(question: str) -> Dict:
    normalizar = normalize_question(question)
    top_results = embedding_index.search(normalizar, top_k=5)

    db = SessionLocal()
    libros = []
    
    for libro_id, score in top_results:
        # 🔥 Cargar con relaciones usando joinedload
        libro = db.query(Libro).options(
            joinedload(Libro.autores),
            joinedload(Libro.ejemplares)
        ).filter(Libro.id_libro == libro_id).first()
        
        if libro:
            disponibles = get_available_copies(db, libro_id)
            setattr(libro, 'disponibles', len(disponibles))
            libros.append(libro)
    
    db.close()

    if not libros:
        answer = "No encontré libros que coincidan con tu consulta. ¿Puedes intentar con otras palabras?"
    else:
        titles = ", ".join([f"'{b.titulo}'" for b in libros[:3]])
        total = len(libros)
        answer = f"Encontré {total} libro(s) relacionados. Los más relevantes son: {titles}. "
        disp_info = []
        for b in libros:
            disp = getattr(b, 'disponibles', 0)
            if disp > 0:
                disp_info.append(f"'{b.titulo}' tiene {disp} ejemplares disponibles")
        if disp_info:
            answer += " " + ". ".join(disp_info)
        else:
            answer += " No hay ejemplares disponibles en este momento."

    return {
        "answer": answer,
        "books": libros
    }