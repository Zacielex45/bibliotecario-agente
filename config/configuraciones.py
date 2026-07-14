from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    # Aquí le dices: "Busca en el archivo .env"
    model_config = SettingsConfigDict(env_file='.env', env_file_encoding='utf-8')
    DATABASE_URL: str = "mysql+pymysql://root:password@localhost:3306/biblioteca_uae"
    MODEL_NAME: str = "all-MiniLM-L6-v2"
    EMBEDDING_DIM: int = 384
    FAISS_INDEX_PATH: str = "./faiss_index.bin"

    # Parámetros del pool de las conexiones a la base de datos
    DB_POOL_SIZE: int = 10
    DB_MAX_OVERFLOW: int = 20
    DB_POOL_TIMEOUT: int = 30
    DB_POOL_RECYCLE: int = 1800
    DB_POOL_PRE_PING: bool = True

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"

settings = Settings()