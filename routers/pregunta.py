from fastapi import APIRouter, HTTPException
from schemas import schemas
from services.agente import pregunta_ask

router = APIRouter(prefix="/ask", tags=["ask"])

@router.post("/", response_model=schemas.preguntaResponse)
def ask(request: schemas.preguntaRequest):
    try:
        result = pregunta_ask(request.question)
        return schemas.preguntaResponse(
            respuesta=result["answer"],  # ← Usa "answer"
            libros=result["books"]         # ← Usa "books"
        )
    except Exception as e:
        raise HTTPException(500, f"Error procesando la pregunta: {str(e)}")