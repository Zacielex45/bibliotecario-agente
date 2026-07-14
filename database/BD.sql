DROP DATABASE IF EXISTS biblioteca_uae;
CREATE DATABASE IF NOT EXISTS biblioteca_uae CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;
USE biblioteca_uae;

-- Tabla de títulos
CREATE TABLE libros (
    id_libro INT AUTO_INCREMENT PRIMARY KEY,
    codigo_interno VARCHAR(20) NOT NULL,
    clasificacion VARCHAR(15) NOT NULL,
    titulo VARCHAR(500) NOT NULL,
    contenido TEXT,
    año INT,
    total_ejemplares INT NOT NULL,
    portada VARCHAR(255),
    created_at TIMESTAMP DEFAULT NOW()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Tabla de autores (unicidad insensible a mayúsculas)
CREATE TABLE autores (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(300) NOT NULL,
    nombre_lower VARCHAR(300) GENERATED ALWAYS AS (LOWER(nombre)) VIRTUAL
);

CREATE UNIQUE INDEX idx_autores_nombre_uniq ON autores (nombre_lower);

-- Relación muchos a muchos corregida
CREATE TABLE libro_autor (
    libro_id INT NOT NULL,
    autor_id INT NOT NULL,
    PRIMARY KEY (libro_id, autor_id),
    FOREIGN KEY (libro_id) REFERENCES libros(id_libro) ON DELETE CASCADE,
    FOREIGN KEY (autor_id) REFERENCES autores(id) ON DELETE CASCADE
);

CREATE TABLE ejemplares (
    id_ejemplar INT AUTO_INCREMENT PRIMARY KEY,
    id_libro INT NOT NULL,
    num_copia INT NOT NULL,
    estado ENUM('Disponible','Prestado','Extraviado','En reparación','Reservado') DEFAULT 'Disponible',
    fecha_devolucion DATE NULL,
    signatura VARCHAR(100) NOT NULL,
    edificio VARCHAR(50) DEFAULT 'CIA 01',
    seccion VARCHAR(100) DEFAULT 'General',
    pasillo VARCHAR(50) DEFAULT 'A',
    estanteria VARCHAR(50) NOT NULL,
    balda VARCHAR(50) NOT NULL,
    FOREIGN KEY (id_libro) REFERENCES libros(id_libro) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Índices
CREATE INDEX idx_estado ON ejemplares(estado);
CREATE INDEX idx_signatura ON ejemplares(signatura);
CREATE INDEX idx_libro_copia ON ejemplares(id_libro, num_copia);
CREATE INDEX idx_libros_codigo ON libros(codigo_interno);
