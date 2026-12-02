"""Servicos: regras de negocio do sistema de biblioteca."""

from typing import Optional

from db import consulta, transacao
from errors import NaoEncontradoError, RegraNegocioError
from models import EmprestimoRelatorio, Livro, Usuario
import repositories as repo


# ------------------------------------------------------------
# Livros
# ------------------------------------------------------------
def cadastrar_livro(titulo: str, autor: Optional[str], isbn: Optional[str],
                    ano: Optional[int]) -> int:
    titulo = (titulo or "").strip()
    if not titulo:
        raise RegraNegocioError("O titulo do livro e obrigatorio.")

    livro = Livro(
        titulo=titulo,
        autor=(autor or "").strip() or None,
        isbn=(isbn or "").strip() or None,  # vazio -> None para nao colidir com UNIQUE
        ano=ano,
        disponivel=True,
    )
    with transacao() as conn:
        return repo.inserir_livro(conn, livro)


def listar_livros(filtro: Optional[str] = None) -> list[Livro]:
    with consulta() as conn:
        return repo.listar_livros(conn, filtro)


def obter_livro(livro_id: int) -> Livro:
    with consulta() as conn:
        return repo.buscar_livro_por_id(conn, livro_id)


def atualizar_livro(livro_id: int, titulo: str, autor: Optional[str],
                    isbn: Optional[str], ano: Optional[int]) -> None:
    titulo = (titulo or "").strip()
    if not titulo:
        raise RegraNegocioError("O titulo do livro e obrigatorio.")

    with transacao() as conn:
        atual = repo.buscar_livro_por_id(conn, livro_id)
        atual.titulo = titulo
        atual.autor = (autor or "").strip() or None
        atual.isbn = (isbn or "").strip() or None
        atual.ano = ano
        # Nao mexemos em disponivel: quem muda esse campo e o fluxo de emprestimo/devolucao.
        repo.atualizar_livro(conn, atual)


def remover_livro(livro_id: int) -> None:
    with transacao() as conn:
        # RN05: nao remover livro com emprestimo ativo
        if repo.livro_tem_emprestimo_ativo(conn, livro_id):
            raise RegraNegocioError(
                "Este livro possui emprestimo ativo e nao pode ser removido. "
                "Registre a devolucao antes."
            )
        repo.remover_livro(conn, livro_id)


# ------------------------------------------------------------
# Usuarios
# ------------------------------------------------------------
def cadastrar_usuario(nome: str, email: str, telefone: Optional[str]) -> int:
    nome = (nome or "").strip()
    email = (email or "").strip()
    if not nome:
        raise RegraNegocioError("O nome do usuario e obrigatorio.")
    if not email:
        raise RegraNegocioError("O e-mail do usuario e obrigatorio.")

    usuario = Usuario(
        nome=nome,
        email=email,
        telefone=(telefone or "").strip() or None,
        ativo=True,
    )
    with transacao() as conn:
        return repo.inserir_usuario(conn, usuario)


def listar_usuarios(filtro: Optional[str] = None) -> list[Usuario]:
    with consulta() as conn:
        return repo.listar_usuarios(conn, filtro)


def obter_usuario(usuario_id: int) -> Usuario:
    with consulta() as conn:
        return repo.buscar_usuario_por_id(conn, usuario_id)


def atualizar_usuario(usuario_id: int, nome: str, email: str,
                      telefone: Optional[str], ativo: bool) -> None:
    nome = (nome or "").strip()
    email = (email or "").strip()
    if not nome:
        raise RegraNegocioError("O nome do usuario e obrigatorio.")
    if not email:
        raise RegraNegocioError("O e-mail do usuario e obrigatorio.")

    with transacao() as conn:
        atual = repo.buscar_usuario_por_id(conn, usuario_id)
        atual.nome = nome
        atual.email = email
        atual.telefone = (telefone or "").strip() or None
        atual.ativo = ativo
        repo.atualizar_usuario(conn, atual)


def remover_usuario(usuario_id: int) -> None:
    with transacao() as conn:
        if repo.usuario_tem_emprestimo_ativo(conn, usuario_id):
            raise RegraNegocioError(
                "Este usuario possui emprestimo ativo e nao pode ser removido. "
                "Registre a devolucao antes."
            )
        repo.remover_usuario(conn, usuario_id)


# ------------------------------------------------------------
# Emprestimos
# ------------------------------------------------------------
def registrar_emprestimo(livro_id: int, usuario_id: int) -> int:
    """Registra um emprestimo aplicando RN01, RN02 e RN03.

    A transacao cobre o INSERT do emprestimo e o UPDATE do livro,
    garantindo que nao haja estado intermediario inconsistente.
    """
    with transacao() as conn:
        livro = repo.buscar_livro_por_id(conn, livro_id)      # RN03
        usuario = repo.buscar_usuario_por_id(conn, usuario_id)  # RN03

        if not livro.disponivel:                                # RN01
            raise RegraNegocioError(
                f"O livro '{livro.titulo}' nao esta disponivel para emprestimo."
            )
        if not usuario.ativo:                                   # RN02
            raise RegraNegocioError(
                f"O usuario '{usuario.nome}' esta inativo e nao pode tomar emprestimo."
            )

        return repo.inserir_emprestimo(conn, livro_id, usuario_id)


def devolver_livro(emprestimo_id: int) -> None:
    """Devolucao via stored procedure.

    Usa consulta() e nao transacao(): a procedure gerencia a propria
    transacao internamente (RN04).
    """
    with consulta() as conn:
        repo.chamar_devolucao(conn, emprestimo_id)


def relatorio_emprestimos() -> list[EmprestimoRelatorio]:
    with consulta() as conn:
        return repo.relatorio_emprestimos(conn)

def remover_emprestimo(emprestimo_id: int) -> None:
    with transacao() as conn:
        repo.remover_emprestimo(conn, emprestimo_id)