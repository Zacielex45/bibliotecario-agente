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

# ----------------------------
# 1. Funciones auxiliares
# ----------------------------

def limpiar_autor(nombre: str) -> str:
    if not nombre:
        return ""
    return " ".join(nombre.strip().split()).upper()

def generar_signatura(clasificacion: str, autor: str, titulo: str, anio: int | None) -> str:
    palabras = autor.split()
    if palabras:
        apellido = palabras[0][:3].upper()
    else:
        apellido = "XXX"
    titulo_limpio = re.sub(r'^[¿¡"]?\s*', '', titulo)
    if titulo_limpio:
        primera_letra = titulo_limpio[0].upper()
    else:
        primera_letra = "X"
    anio_str = str(anio) if anio else ""
    return f"{clasificacion} {apellido} {primera_letra} {anio_str}".strip()

def determinar_ubicacion(clasificacion: str, año: int | None):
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
    logger.info(f"📂 Leyendo archivo: {ruta_excel}")
    
    # Leer el archivo sin asumir encabezado para inspeccionar
    df_raw = pd.read_excel(ruta_excel, header=None, sheet_name="INFORMATICA")
    
    # Buscar la fila que contiene los nombres de columna (buscamos "CODIGO INTERNO")
    header_row = None
    for i, row in df_raw.iterrows():
        # Convertir fila a string y buscar palabras clave
        row_str = " ".join([str(x) for x in row.values if pd.notna(x)])
        if "CODIGO" in row_str and "INTERNO" in row_str:
            header_row = i
            break
    
    if header_row is None:
        logger.error("No se encontró la fila de encabezado con 'CODIGO INTERNO'")
        logger.info("Las primeras filas son:")
        for i in range(min(10, len(df_raw))):
            logger.info(f"Fila {i}: {df_raw.iloc[i].tolist()}")
        return
    
    # Leer nuevamente usando esa fila como encabezado
    df = pd.read_excel(ruta_excel, sheet_name="INFORMATICA", header=header_row) # type: ignore
    
    # Limpiar nombres de columnas: eliminar espacios y caracteres extraños
    df.columns = df.columns.str.strip().str.replace(r'\s+', ' ', regex=True)
    # También convertir a mayúsculas para estandarizar
    # Pero conservamos los nombres originales, solo los normalizamos
    df.columns = df.columns.str.upper()
    
    logger.info(f"📋 Columnas encontradas: {df.columns.tolist()}")
    
    # Verificar columnas necesarias
    columnas_requeridas = ["CODIGO INTERNO", "CLASIFICACION", "AUTOR", "TITULO", "CONTENIDO", "AÑO", "EJ."]
    # Ajustar si hay diferencias (ej: "EJ" sin punto)
    for col in columnas_requeridas:
        if col not in df.columns:
            # Buscar alternativas
            alt = [c for c in df.columns if col.replace(".", "") in c.replace(".", "")]
            if alt:
                logger.warning(f"Columna '{col}' no encontrada, usando '{alt[0]}'")
                # Renombrar
                df.rename(columns={alt[0]: col}, inplace=True)
            else:
                logger.error(f"Columna requerida '{col}' no encontrada. Abortando.")
                return
    
    # Filtrar filas vacías (si el código interno es NaN o vacío)
    df = df.dropna(subset=["CODIGO INTERNO"])
    df = df[df["CODIGO INTERNO"].astype(str).str.strip() != ""]
    
    logger.info(f"📊 Se encontraron {len(df)} registros para procesar.")
    
    db = SessionLocal()
    try:
        # Limpiar tablas
        logger.info("🧹 Limpiando tablas existentes...")
        db.execute(text("SET FOREIGN_KEY_CHECKS = 0"))
        db.query(LibroAutor).delete()
        db.query(Ejemplar).delete()
        db.query(Libro).delete()
        db.query(Autor).delete()
        db.execute(text("SET FOREIGN_KEY_CHECKS = 1"))
        db.commit()
        logger.info("✅ Tablas limpias.")
        
        for idx, row in df.iterrows():
            codigo_interno = str(row["CODIGO INTERNO"]).strip()
            clasificacion = str(row["CLASIFICACION"]).strip()
            autor_nombre = limpiar_autor(row["AUTOR"] if pd.notna(row["AUTOR"]) else "")
            titulo = str(row["TITULO"]).strip()
            contenido = str(row["CONTENIDO"]).strip() if pd.notna(row["CONTENIDO"]) else ""
            año = int(row["AÑO"]) if pd.notna(row["AÑO"]) else None
            total_ejemplares = int(row["EJ."]) if pd.notna(row["EJ."]) else 0
            
            if not autor_nombre:
                logger.warning(f"⚠️ Fila {idx+1}: Autor vacío para '{titulo}', se omite.")
                continue
            
            # Insertar autor
            autor = db.query(Autor).filter(Autor.nombre == autor_nombre).first()
            if not autor:
                autor = Autor(nombre=autor_nombre)
                db.add(autor)
                db.flush()
                logger.debug(f"👤 Nuevo autor: {autor_nombre}")
            
            # Insertar libro
            libro = Libro(
                codigo_interno=codigo_interno,
                clasificacion=clasificacion,
                titulo=titulo,
                contenido=contenido,
                año=año,
                total_ejemplares=total_ejemplares,
                portada=None
            )
            db.add(libro)
            db.flush()
            
            # Relacionar
            db.add(LibroAutor(libro_id=libro.id_libro, autor_id=autor.id))
            
            # Generar ejemplares
            if total_ejemplares > 0:
                edificio, seccion, pasillo, estanteria, balda = determinar_ubicacion(clasificacion, año)
                signatura_base = generar_signatura(clasificacion, autor_nombre, titulo, año)
                for copia_num in range(1, total_ejemplares + 1):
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
            
            logger.info(f"✅ Libro '{titulo[:50]}...' procesado ({total_ejemplares} ejemplares)")
        
        db.commit()
        logger.info("🎉 ¡Carga completada con éxito!")
    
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
    archivo_excel = "INFORMATICA.xlsx"
    if not os.path.exists(archivo_excel):
        logger.error(f"❌ No se encontró el archivo '{archivo_excel}' en la raíz.")
        logger.info("Por favor, coloca el archivo Excel en el mismo directorio que este script.")
    else:
        cargar_datos_excel(archivo_excel)
        logger.info("🚀 Ahora ejecuta 'python init_index.py' para reconstruir el índice FAISS.")