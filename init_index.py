# init_index.py
from util.embeddings import embedding_index

if __name__ == "__main__":
    print("🔄 Reconstruyendo índice FAISS desde la base de datos...")
    try:
        embedding_index._rebuild_from_db()
        print("¡Índice actualizado correctamente!")
        print(f"   Total de libros indexados: {len(embedding_index.metadata)}")
    except Exception as e:
        print(f"❌ Error al reconstruir el índice: {e}")
        raise