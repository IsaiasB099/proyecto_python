-- IF NOT EXISTS permite ejecutar este archivo en cada arranque sin perder datos.

CREATE TABLE IF NOT EXISTS notas (
    -- AUTOINCREMENT evita reutilizar el id de una nota borrada.
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    texto     TEXT NOT NULL,
    creada_en TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP  -- en UTC
);

CREATE TABLE IF NOT EXISTS etiquetas (
    id      INTEGER PRIMARY KEY,
    nota_id INTEGER NOT NULL REFERENCES notas (id) ON DELETE CASCADE,
    nombre  TEXT NOT NULL,
    UNIQUE (nota_id, nombre)
);

-- El UNIQUE ya crea un índice que sirve para buscar por nota_id;
-- este acelera la búsqueda por nombre de etiqueta.
CREATE INDEX IF NOT EXISTS idx_etiquetas_nombre ON etiquetas (nombre);
