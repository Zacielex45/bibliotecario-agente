from fastapi import FastAPI
from routers import libro, pregunta
from database.db import engine, Base
from util.embeddings import embedding_index  # Inicializa índice al arrancar

app = FastAPI(title="Agente Bibliotecario IA", version="1.0")

# Incluir routers
app.include_router(libro.router)
app.include_router(pregunta.router)

@app.on_event("startup")
def startup():
    embedding_index.load_or_create()

@app.get("/")
def root():
    return {"message": "Agente Bibliotecario IA funcionando. Usa /docs para Swagger."}