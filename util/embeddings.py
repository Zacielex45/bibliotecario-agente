import faiss
import numpy as np
from sentence_transformers import SentenceTransformer
from config.configuraciones import settings
import os
import json

model = SentenceTransformer(settings.MODEL_NAME)
dim = settings.EMBEDDING_DIM

class EmbeddingIndex:
    def __init__(self): 
        self.index = faiss.IndexFlatL2(dim)
        self.metadata = []  # lista de (libro_id, titulo)
        self.load_or_create()

    def load_or_create(self):
        if os.path.exists(settings.FAISS_INDEX_PATH):
            self.index = faiss.read_index(settings.FAISS_INDEX_PATH)
            self._load_metadata()
        else:
            self.index = faiss.IndexFlatL2(dim)
            self.metadata = []
            self._rebuild_from_db()

    def _save_metadata(self):
        with open(settings.FAISS_INDEX_PATH + ".meta", "w") as f:
            json.dump(self.metadata, f)

    def _load_metadata(self):
        try:
            with open(settings.FAISS_INDEX_PATH + ".meta", "r") as f:
                self.metadata = json.load(f)
        except FileNotFoundError:
            self.metadata = []

    def add_book(self, libro_id: int, texto: str):
        embedding = model.encode(texto, convert_to_tensor=False)
        embedding = np.array(embedding).astype('float32').reshape(1, -1)
        self.index.add(embedding)
        self.metadata.append((libro_id, texto[:50]))
        self._save_metadata()
        faiss.write_index(self.index, settings.FAISS_INDEX_PATH)

    def search(self, query: str, top_k: int = 5):
        q_emb = model.encode(query, convert_to_tensor=False)
        q_emb = np.array(q_emb).astype('float32').reshape(1, -1)
        distances, indices = self.index.search(q_emb, top_k)
        results = []
        for idx, dist in zip(indices[0], distances[0]):
            if idx >= 0 and idx < len(self.metadata):
                libro_id = self.metadata[idx][0]
                results.append((libro_id, float(dist)))
        return results

    def _rebuild_from_db(self):
        from database.db import SessionLocal
        from models.models import Libro
        db = SessionLocal()
        libros = db.query(Libro).all()
        self.index = faiss.IndexFlatL2(dim)
        self.metadata = []
        for libro in libros:
            texto = f"{libro.titulo} {libro.contenido or ''}"
            emb = model.encode(texto, convert_to_tensor=False)
            emb = np.array(emb).astype('float32').reshape(1, -1)
            self.index.add(emb)
            self.metadata.append((libro.id_libro, libro.titulo))
        db.close()
        faiss.write_index(self.index, settings.FAISS_INDEX_PATH)
        self._save_metadata()

# Instancia global (se crea al importar)
embedding_index = EmbeddingIndex()