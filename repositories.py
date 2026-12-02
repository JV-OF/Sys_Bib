"""Repositorios: todo o SQL do sistema."""

from datetime import datetime, timedelta
from typing import Optional

import mysql.connector

from config import PRAZO_DIAS
from errors import NaoEncontradoError, PersistenciaError, RegraNegocioError
from models import Emprestimo, EmprestimoRelatorio, Livro, Usuario


# ------------------------------------------------------------
# Helpers de traducao de erro
# ------------------------------------------------------------
def _traduzir_erro(e: mysql.connector.Error):
    """Converte erros do MariaDB em excecoes de dominio."""
    if e.errno == 1644:
        # SIGNAL SQLSTATE '45000' vindo de stored procedure
        raise RegraNegocioError(e.msg) from e
    if e.errno == 1062:
        # Duplicate entry (violacao de UNIQUE)
        raise RegraNegocioError("Registro duplicado: " + e.msg) from e
    if e.errno == 1451:
        # Cannot delete or update a parent row (FK)
        raise RegraNegocioError(
            "Este registro esta vinculado a um emprestimo e nao pode ser removido."
        ) from e
    if e.errno == 1452:
        # Cannot add or update a child row (FK)
        raise RegraNegocioError(
            "Livro ou usuario informado nao existe."
        ) from e
    raise PersistenciaError(str(e)) from e


def _mapear_livro(row) -> Livro:
    return Livro(
        id=row[0], titulo=row[1], autor=row[2], isbn=row[3],
        ano=row[4], disponivel=bool(row[5]), criado_em=row[6],
    )


def _mapear_usuario(row) -> Usuario:
    return Usuario(
        id=row[0], nome=row[1], email=row[2], telefone=row[3],
        ativo=bool(row[4]), criado_em=row[5],
    )


def _mapear_emprestimo(row) -> Emprestimo:
    return Emprestimo(
        id=row[0], livro_id=row[1], usuario_id=row[2],
        data_emprestimo=row[3], data_prevista=row[4],
        data_devolucao=row[5], status=row[6],
    )


# ------------------------------------------------------------
# Livros
# ------------------------------------------------------------
def inserir_livro(conn, livro: Livro) -> int:
    cursor = conn.cursor()
    try:
        cursor.execute(
            """INSERT INTO livros (titulo, autor, isbn, ano, disponivel)
               VALUES (%s, %s, %s, %s, %s)""",
            (livro.titulo, livro.autor, livro.isbn, livro.ano, livro.disponivel),
        )
        return cursor.lastrowid
    except mysql.connector.Error as e:
        _traduzir_erro(e)
    finally:
        cursor.close()


def listar_livros(conn, filtro: Optional[str] = None) -> list[Livro]:
    cursor = conn.cursor()
    try:
        if filtro:
            cursor.execute(
                """SELECT id, titulo, autor, isbn, ano, disponivel, criado_em
                   FROM livros
                   WHERE titulo LIKE %s OR autor LIKE %s
                   ORDER BY titulo""",
                (f"%{filtro}%", f"%{filtro}%"),
            )
        else:
            cursor.execute(
                """SELECT id, titulo, autor, isbn, ano, disponivel, criado_em
                   FROM livros
                   ORDER BY titulo"""
            )
        return [_mapear_livro(row) for row in cursor.fetchall()]
    finally:
        cursor.close()


def buscar_livro_por_id(conn, livro_id: int) -> Livro:
    cursor = conn.cursor()
    try:
        cursor.execute(
            """SELECT id, titulo, autor, isbn, ano, disponivel, criado_em
               FROM livros WHERE id = %s""",
            (livro_id,),
        )
        row = cursor.fetchone()
        if not row:
            raise NaoEncontradoError(f"Livro {livro_id} nao encontrado.")
        return _mapear_livro(row)
    finally:
        cursor.close()


def atualizar_livro(conn, livro: Livro) -> None:
    cursor = conn.cursor()
    try:
        cursor.execute(
            """UPDATE livros
               SET titulo = %s, autor = %s, isbn = %s, ano = %s, disponivel = %s
               WHERE id = %s""",
            (livro.titulo, livro.autor, livro.isbn, livro.ano,
             livro.disponivel, livro.id),
        )
        if cursor.rowcount == 0:
            raise NaoEncontradoError(f"Livro {livro.id} nao encontrado.")
    except mysql.connector.Error as e:
        _traduzir_erro(e)
    finally:
        cursor.close()


def remover_livro(conn, livro_id: int) -> None:
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM livros WHERE id = %s", (livro_id,))
        if cursor.rowcount == 0:
            raise NaoEncontradoError(f"Livro {livro_id} nao encontrado.")
    except mysql.connector.Error as e:
        _traduzir_erro(e)
    finally:
        cursor.close()


# ------------------------------------------------------------
# Usuarios
# ------------------------------------------------------------
def inserir_usuario(conn, usuario: Usuario) -> int:
    cursor = conn.cursor()
    try:
        cursor.execute(
            """INSERT INTO usuarios (nome, email, telefone, ativo)
               VALUES (%s, %s, %s, %s)""",
            (usuario.nome, usuario.email, usuario.telefone, usuario.ativo),
        )
        return cursor.lastrowid
    except mysql.connector.Error as e:
        _traduzir_erro(e)
    finally:
        cursor.close()


def listar_usuarios(conn, filtro: Optional[str] = None) -> list[Usuario]:
    cursor = conn.cursor()
    try:
        if filtro:
            cursor.execute(
                """SELECT id, nome, email, telefone, ativo, criado_em
                   FROM usuarios
                   WHERE nome LIKE %s OR email LIKE %s
                   ORDER BY nome""",
                (f"%{filtro}%", f"%{filtro}%"),
            )
        else:
            cursor.execute(
                """SELECT id, nome, email, telefone, ativo, criado_em
                   FROM usuarios ORDER BY nome"""
            )
        return [_mapear_usuario(row) for row in cursor.fetchall()]
    finally:
        cursor.close()


def buscar_usuario_por_id(conn, usuario_id: int) -> Usuario:
    cursor = conn.cursor()
    try:
        cursor.execute(
            """SELECT id, nome, email, telefone, ativo, criado_em
               FROM usuarios WHERE id = %s""",
            (usuario_id,),
        )
        row = cursor.fetchone()
        if not row:
            raise NaoEncontradoError(f"Usuario {usuario_id} nao encontrado.")
        return _mapear_usuario(row)
    finally:
        cursor.close()


def atualizar_usuario(conn, usuario: Usuario) -> None:
    cursor = conn.cursor()
    try:
        cursor.execute(
            """UPDATE usuarios
               SET nome = %s, email = %s, telefone = %s, ativo = %s
               WHERE id = %s""",
            (usuario.nome, usuario.email, usuario.telefone,
             usuario.ativo, usuario.id),
        )
        if cursor.rowcount == 0:
            raise NaoEncontradoError(f"Usuario {usuario.id} nao encontrado.")
    except mysql.connector.Error as e:
        _traduzir_erro(e)
    finally:
        cursor.close()


def remover_usuario(conn, usuario_id: int) -> None:
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM usuarios WHERE id = %s", (usuario_id,))
        if cursor.rowcount == 0:
            raise NaoEncontradoError(f"Usuario {usuario_id} nao encontrado.")
    except mysql.connector.Error as e:
        _traduzir_erro(e)
    finally:
        cursor.close()


# ------------------------------------------------------------
# Emprestimos
# ------------------------------------------------------------
def inserir_emprestimo(conn, livro_id: int, usuario_id: int) -> int:
    """Cria o emprestimo e marca o livro como indisponivel.
    Deve ser chamado dentro de db.transacao() para garantir atomicidade."""
    cursor = conn.cursor()
    data_prevista = datetime.now() + timedelta(days=PRAZO_DIAS)
    try:
        cursor.execute(
            """INSERT INTO emprestimos (livro_id, usuario_id, data_prevista)
               VALUES (%s, %s, %s)""",
            (livro_id, usuario_id, data_prevista),
        )
        emprestimo_id = cursor.lastrowid
        cursor.execute(
            "UPDATE livros SET disponivel = FALSE WHERE id = %s",
            (livro_id,),
        )
        return emprestimo_id
    except mysql.connector.Error as e:
        _traduzir_erro(e)
    finally:
        cursor.close()


def listar_emprestimos_por_usuario(conn, usuario_id: int) -> list[Emprestimo]:
    cursor = conn.cursor()
    try:
        cursor.execute(
            """SELECT id, livro_id, usuario_id, data_emprestimo,
                      data_prevista, data_devolucao, status
               FROM emprestimos
               WHERE usuario_id = %s
               ORDER BY data_emprestimo DESC""",
            (usuario_id,),
        )
        return [_mapear_emprestimo(row) for row in cursor.fetchall()]
    finally:
        cursor.close()


def livro_tem_emprestimo_ativo(conn, livro_id: int) -> bool:
    cursor = conn.cursor()
    try:
        cursor.execute(
            """SELECT COUNT(*) FROM emprestimos
               WHERE livro_id = %s AND status = 'emprestado'""",
            (livro_id,),
        )
        return cursor.fetchone()[0] > 0
    finally:
        cursor.close()


def usuario_tem_emprestimo_ativo(conn, usuario_id: int) -> bool:
    cursor = conn.cursor()
    try:
        cursor.execute(
            """SELECT COUNT(*) FROM emprestimos
               WHERE usuario_id = %s AND status = 'emprestado'""",
            (usuario_id,),
        )
        return cursor.fetchone()[0] > 0
    finally:
        cursor.close()


def relatorio_emprestimos(conn) -> list[EmprestimoRelatorio]:
    """Consulta com juncao entre emprestimos, livros e usuarios (requisito 4b)."""
    cursor = conn.cursor()
    try:
        cursor.execute(
            """SELECT e.id, l.titulo, u.nome,
                      e.data_emprestimo, e.data_prevista, e.data_devolucao, e.status,
                        CASE
                          WHEN e.status = 'devolvido' THEN '-'
                          WHEN e.data_prevista < NOW() THEN 'Atrasado'
                          ELSE 'Regular'
                      END AS situacao
               FROM emprestimos e
               JOIN livros l   ON l.id = e.livro_id
               JOIN usuarios u ON u.id = e.usuario_id
               ORDER BY e.data_emprestimo DESC"""
        )
        return [
            EmprestimoRelatorio(
                id=row[0], livro=row[1], usuario=row[2],
                data_emprestimo=row[3], data_prevista=row[4],
                data_devolucao=row[5], status=row[6],
                 situacao=row[7],
            )
            for row in cursor.fetchall()
        ]
    finally:
        cursor.close()


def chamar_devolucao(conn, emprestimo_id: int) -> None:
    """Chama a stored procedure sp_devolver_livro (requisito 4c).

    Importante: a procedure gerencia a propria transacao (START TRANSACTION
    e COMMIT internos). Portanto, chame esta funcao com db.consulta(), e
    nunca dentro de db.transacao(), para evitar conflito de transacoes.
    """
    cursor = conn.cursor()
    try:
        cursor.callproc("sp_devolver_livro", (emprestimo_id,))
        # Consome eventuais result sets devolvidos pela procedure
        for result in cursor.stored_results():
            result.fetchall()
    except mysql.connector.Error as e:
        _traduzir_erro(e)
    finally:
        cursor.close()

def remover_emprestimo(conn, emprestimo_id: int) -> None:
    """Remove um emprestimo ja devolvido. Emprestimos ativos sao bloqueados (RN08)."""
    cursor = conn.cursor()
    try:
        cursor.execute(
            "SELECT status FROM emprestimos WHERE id = %s FOR UPDATE",
            (emprestimo_id,),
        )
        row = cursor.fetchone()
        if not row:
            raise NaoEncontradoError(f"Emprestimo {emprestimo_id} nao encontrado.")
        if row[0] == "emprestado":
            raise RegraNegocioError(
                "Este emprestimo esta ativo. Registre a devolucao antes de excluir."
            )
        cursor.execute("DELETE FROM emprestimos WHERE id = %s", (emprestimo_id,))
    except mysql.connector.Error as e:
        _traduzir_erro(e)
    finally:
        cursor.close()