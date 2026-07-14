# load_data.py
import pandas as pd
import re
from sqlalchemy.orm import Session
from sqlalchemy import text
from database.db import SessionLocal, engine
from models.models import Libro, Autor, Ejemplar, LibroAutor
from config.configuraciones import settings
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def limpiar_autor(nombre: str) -> str:
    """Elimina espacios extra y convierte a mayúsculas."""
    if not nombre:
        return ""
    return " ".join(nombre.strip().split()).lower()

def generar_signatura(clasificacion: str, autor: str, titulo: str, año: int | None) -> str:
    """
    Genera signatura siguiendo el patrón:
    CLASIFICACION + 3 primeras letras del apellido + 1ra letra del título + año
    Ej: 001.42 RAZ C 2011
    """
    # Tomar primeras 3 letras del primer apellido (palabra del autor)
    palabras = autor.split()
    if palabras:
        apellido = palabras[0][:3].upper()
    else:
        apellido = "XXX"

    # Primera letra del título (quitando artículos o palabras comunes)
    titulo_limpio = re.sub(r'^[¿¡"]?\s*', '', titulo)  # Quita signos iniciales
    if titulo_limpio:
        primera_letra = titulo_limpio[0].upper()
    else:
        primera_letra = "X"
        
    # Año (últimos 4 dígitos)
    año_str = str(año) if año else ""
    return f"{clasificacion} {apellido} {primera_letra} {año_str}".strip()

def determinar_ubicacion(clasificacion: str, año: int | None) -> tuple:
    """Devuelve (seccion, pasillo, estanteria, balda) según clasificación y año."""
    if clasificacion.startswith("001"):
        seccion = "Colección Metodología"
        estanteria = "EST-01"
    elif clasificacion.startswith("004.6"):
        seccion = "Informática - Redes"
        estanteria = "EST-03"
    elif clasificacion.startswith("004"):
        seccion = "Informática - General"
        estanteria = "EST-02"
    elif clasificacion.startswith("005"):
        seccion = "Informática - Programación"
        estanteria = "EST-04"
    else:
        seccion = "Colección General"
        estanteria = "EST-99"

    balda = "BAL-1" if año and año < 2010 else "BAL-2"
    pasillo = "A"
    edificio = "CIA 01"
    return edificio, seccion, pasillo, estanteria, balda

# ----------------------------
# 2. Función principal de carga
# ----------------------------

def cargar_datos_excel(ruta_excel: str):
    """
    Lee el archivo Excel, limpia las tablas existentes y carga los datos.
    """
    logger.info(f"Leyendo archivo: {ruta_excel}")
    df = pd.read_excel(ruta_excel, sheet_name="INFORMATICA", header=6)  # Los datos empiezan en fila 7 (0-index 6)

    # Limpiar columnas: eliminar espacios y renombrar
    df.columns = df.columns.str.strip()
    # Las columnas esperadas: CODIGO INTERNO, CLASIFICACION, AUTOR, TITULO, CONTENIDO, AÑO, EJ.
    # Puede haber columnas vacías al final, las ignoramos.

    # Filtrar filas vacías (si el código interno es NaN o vacío)
    df = df.dropna(subset=["CODIGO INTERNO"])
    df = df[df["CODIGO INTERNO"].astype(str).str.strip() != ""]

    logger.info(f"Se encontraron {len(df)} registros para procesar.")

    db = SessionLocal()

    try:
        # ----------------------------
        # 2.1 Limpiar tablas existentes para asegurar consistencia
        # ----------------------------
        logger.info("Limpiando tablas existentes...")
        # Desactivar restricciones de clave foránea temporalmente (MySQL)
        db.execute(text("SET FOREIGN_KEY_CHECKS = 0"))
        db.query(LibroAutor).delete()
        db.query(Ejemplar).delete()
        db.query(Libro).delete()
        db.query(Autor).delete()
        db.execute(text("SET FOREIGN_KEY_CHECKS = 1"))
        db.commit()
        logger.info("✅ Tablas limpias.")

        # ----------------------------
        # 2.2 Procesar cada fila
        # ----------------------------
        for fila_num, (_, row) in enumerate(df.iterrows(), start=1):
            codigo_interno = str(row["CODIGO INTERNO"]).strip()
            clasificacion = str(row["CLASIFICACION"]).strip()
            autor_nombre = limpiar_autor(row["AUTOR"] if pd.notna(row["AUTOR"]) else "")
            titulo = str(row["TITULO"]).strip()
            contenido = str(row["CONTENIDO"]).strip() if pd.notna(row["CONTENIDO"]) else ""
            año = int(row["AÑO"]) if pd.notna(row["AÑO"]) else None
            total_ejemplares = int(row["EJ."]) if pd.notna(row["EJ."]) else 0

            if not autor_nombre:
                logger.warning(f"   Fila {fila_num}: Autor vacío para '{titulo}', se omite.")
                continue

            # ----------------------------
            # 2.3 Insertar autor (búsqueda por nombre único)
            # ----------------------------
            autor = db.query(Autor).filter(Autor.nombre == autor_nombre).first()
            if not autor:
                autor = Autor(nombre=autor_nombre)
                db.add(autor)
                db.flush()  # Obtiene el ID
                logger.debug(f"Nuevo autor: {autor_nombre}")

            # ----------------------------
            # 2.4 Insertar libro
            # ----------------------------
            libro = Libro(
                codigo_interno=codigo_interno,
                clasificacion=clasificacion,
                titulo=titulo,
                contenido=contenido,
                año=año,
                total_ejemplares=total_ejemplares,
                portada=None  # Podrías añadir portada si la tienes
            )
            db.add(libro)
            db.flush()  # Obtiene el id_libro

            # ----------------------------
            # 2.5 Relacionar libro-autor
            # ----------------------------
            db.add(LibroAutor(libro_id=libro.id_libro, autor_id=autor.id))

            # ----------------------------
            # 2.6 Generar ejemplares
            # ----------------------------
            if total_ejemplares > 0:
                edificio, seccion, pasillo, estanteria, balda = determinar_ubicacion(clasificacion, año)
                signatura_base = generar_signatura(clasificacion, autor_nombre, titulo, año)

                for copia_num in range(1, total_ejemplares + 1):
                    # Para distinguir copias, se añade un sufijo (ej: -01, -02...)
                    signatura = f"{signatura_base}-{copia_num:02d}"
                    ejemplar = Ejemplar(
                        id_libro=libro.id_libro,
                        num_copia=copia_num,
                        estado="Disponible",
                        fecha_devolucion=None,
                        signatura=signatura,
                        edificio=edificio,
                        seccion=seccion,
                        pasillo=pasillo,
                        estanteria=estanteria,
                        balda=balda
                    )
                    db.add(ejemplar)

            logger.info(f"Libro '{titulo[:50]}...' procesado ({total_ejemplares} ejemplares)")

        # ----------------------------
        # 2.7 Commit final
        # ----------------------------
        db.commit()
        logger.info("¡Carga completada con éxito!")

    except Exception as e:
        db.rollback()
        logger.error(f"❌ Error durante la carga: {e}")
        raise
    finally:
        db.close()

# ----------------------------
# 3. Ejecución directa
# ----------------------------
if __name__ == "__main__":
    import os
    # Ajusta el nombre del archivo si es diferente
    archivo_excel = "INFORMATICA.xlsx"
    if not os.path.exists(archivo_excel):
        logger.error(f"No se encontró el archivo '{archivo_excel}' en la raíz.")
        logger.info("Por favor, coloca el archivo Excel en el mismo directorio que este script.")
    else:
        cargar_datos_excel(archivo_excel)
        logger.info("Ahora ejecuta 'python init_index.py' para reconstruir el índice FAISS.")