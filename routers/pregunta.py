from fastapi import APIRouter, HTTPException
from schemas import schemas
from services.agente import ask_question

router = APIRouter(prefix="/ask", tags=["ask"])

@router.post("/", response_model=schemas.AskResponse)
def ask(request: schemas.AskRequest):
    try:
        result = ask_question(request.question)
        return schemas.AskResponse(answer=result["answer"], books=result["books"])
    except Exception as e:
        raise HTTPException(500, f"Error procesando la pregunta: {str(e)}")