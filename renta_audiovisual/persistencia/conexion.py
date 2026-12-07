"""E13. Conexión SQLite, esquema y transacciones como context manager.

Referencias: p21_contexto1.py y p22_contexto2.py (``@contextmanager``),
p23_contexto3.py (adquirir y liberar un recurso). Biblioteca: ``sqlite3``
(estándar). Investigación del estudiante: ``row_factory``, ``PRAGMA``,
``executemany`` e ``INSERT ... ON CONFLICT`` en la documentación de sqlite3.
"""

import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager

DDL = """
CREATE TABLE IF NOT EXISTS equipos (
    clave        TEXT PRIMARY KEY CHECK (length(clave) = 8),
    tipo         TEXT NOT NULL CHECK (tipo IN ('CAM', 'ILU', 'AUD')),
    nombre       TEXT NOT NULL CHECK (length(trim(nombre)) > 0),
    precio_base  REAL NOT NULL CHECK (precio_base > 0),
    atributo     INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS productoras (
    clave   TEXT PRIMARY KEY CHECK (length(clave) = 8),
    nombre  TEXT NOT NULL,
    correo  TEXT NOT NULL UNIQUE,
    nivel   TEXT NOT NULL CHECK (nivel IN ('BASICO', 'PLATA', 'ORO'))
);
CREATE TABLE IF NOT EXISTS rentas (
    clave     TEXT PRIMARY KEY CHECK (length(clave) = 8),
    productora   TEXT NOT NULL REFERENCES productoras(clave),
    fecha     TEXT NOT NULL,
    estado    TEXT NOT NULL
              CHECK (estado IN ('ABIERTA', 'EN_CURSO', 'CERRADA', 'CANCELADA')),
    alertada  INTEGER NOT NULL DEFAULT 0 CHECK (alertada IN (0, 1))
);
-- TODO E13: diseña la tabla lineas (composición): llave, llaves foráneas,
-- política de borrado y restricciones. Justifícala en el README (§7).
CREATE TABLE IF NOT EXISTS lineas (
    id      INTEGER PRIMARY KEY,
    renta   TEXT NOT NULL REFERENCES rentas(clave)
            ON DELETE CASCADE,
    equipo  TEXT NOT NULL REFERENCES equipos(clave)
            ON DELETE RESTRICT,
    dias    INTEGER NOT NULL
            CHECK (typeof(dias) = 'integer' AND dias >= 1)
);

CREATE TABLE IF NOT EXISTS lineas (
    id      INTEGER PRIMARY KEY,
    renta   TEXT NOT NULL REFERENCES rentas(clave)
            ON DELETE CASCADE,
    equipo  TEXT NOT NULL REFERENCES equipos(clave)
            ON DELETE RESTRICT,
    dias    INTEGER NOT NULL
            CHECK (typeof(dias) = 'integer' AND dias >= 1)
);

-- EXT.01.1: persistencia del historial de eventos.
CREATE TABLE IF NOT EXISTS eventos (
    id          INTEGER PRIMARY KEY,
    fecha_hora  TEXT NOT NULL,
    evento      TEXT NOT NULL
                CHECK (length(trim(evento)) > 0),
    detalle     TEXT NOT NULL
);
"""




def abrir(ruta: str) -> sqlite3.Connection:
    """Abre y configura una conexión a SQLite.

    Args:
        ruta: Ruta del archivo de base de datos.

    Returns:
        Conexión configurada con el esquema del dominio.

    Raises:
        sqlite3.Error: Si falla la apertura o configuración.
    """
    # TODO E13: implementar `abrir`
    con = sqlite3.connect(ruta, check_same_thread=False)

    try:
        con.execute("PRAGMA foreign_keys = ON")
        con.row_factory = sqlite3.Row
        con.executescript(DDL)
        con.commit()
    except sqlite3.Error:
        con.close()
        raise
    return con
    #raise NotImplementedError


@contextmanager
def transaccion(con: sqlite3.Connection) -> Iterator[sqlite3.Connection]:
    """Gestiona una unidad de trabajo sobre SQLite.

    Args:
        con: Conexión activa a la base de datos.

    Yields:
        Conexión utilizada durante la transacción.

    Raises:
        BaseException: Propaga el error después de revertir los cambios.
    """
    # TODO E13: implementar `transaccion`
    try:
        yield con
        con.commit()
    except BaseException:
        con.rollback()
        raise
    #raise NotImplementedError
