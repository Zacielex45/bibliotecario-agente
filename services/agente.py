from util.embeddings import embedding_index
from services.crud import get_libro_by_id, get_available_copies
from database.db import SessionLocal
from schemas import schemas
from typing import Dict

#se normaliza todo a minusculas y se eliminan espacios al inicio y final
def normalize_question(question: str) -> str:
    return question.lower().strip()

def pregunta_ask(question: str) -> Dict:
    normalizar = normalize_question(question)
    top_results = embedding_index.search(normalizar, top_k=5)

    db = SessionLocal()
    libros = []
    for libro_id, score in top_results:
        libro = get_libro_by_id(db, libro_id)
        if libro:
            disponibles = get_available_copies(db, libro_id)
            setattr(libro, 'disponibles', len(disponibles))
            libros.append(libro)
    db.close()

    if not libros:
        respuesta = "No encontré libros que coincidan con tu consulta. ¿Puedes intentar con otras palabras?"
    else:
        titles = ", ".join([f"'{b.titulo}'" for b in libros[:3]])
        total = len(libros)
        respuesta = f"Encontré {total} libro(s) relacionados. Los más relevantes son: {titles}. "
        disp_info = []
        for b in libros:
            disp = getattr(b, 'disponibles', 0)
            if disp > 0:
                disp_info.append(f"'{b.titulo}' tiene {disp} ejemplares disponibles")
        if disp_info:
            respuesta += " " + ". ".join(disp_info)
        else:
            respuesta += " No hay ejemplares disponibles en este momento."

    return {
        "respuesta": respuesta,
        "libros": libros
    }