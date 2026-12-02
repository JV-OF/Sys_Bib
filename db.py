"""Camada de conexao com o BD."""

from contextlib import contextmanager
import mysql.connector

from config import DB_CONFIG
from errors import PersistenciaError

"""Abre uma nova conexao com o banco."""
def abrir_conexao():
    try:
        return mysql.connector.connect(**DB_CONFIG)
    except mysql.connector.Error as e:
        raise PersistenciaError(f"Falha ao conectar ao banco: {e}") from e


@contextmanager
def transacao():
    """
    Context manager que abre conexao, inicia transacao e garante
    commit em caso de sucesso ou rollback em caso de excecao.

    Uso:
        with transacao() as conn:
            cursor = conn.cursor()
            cursor.execute(...)
    """
    conn = abrir_conexao()
    try:
        conn.start_transaction()
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


@contextmanager
def consulta():
    """
    Context manager para operacoes apenas de leitura.
    Nao inicia transacao explicita e nao faz commit.
    """
    conn = abrir_conexao()
    try:
        yield conn
    finally:
        conn.close()