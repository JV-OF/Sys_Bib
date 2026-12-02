"""Modelos de dominio do sistema de biblioteca."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class Livro:
    id: Optional[int] = None
    titulo: str = ""
    autor: Optional[str] = None
    isbn: Optional[str] = None
    ano: Optional[int] = None
    disponivel: bool = True
    criado_em: Optional[datetime] = None


@dataclass
class Usuario:
    id: Optional[int] = None
    nome: str = ""
    email: str = ""
    telefone: Optional[str] = None
    ativo: bool = True
    criado_em: Optional[datetime] = None


@dataclass
class Emprestimo:
    id: Optional[int] = None
    livro_id: int = 0
    usuario_id: int = 0
    data_emprestimo: Optional[datetime] = None
    data_prevista: Optional[datetime] = None
    data_devolucao: Optional[datetime] = None
    status: str = "emprestado"


@dataclass
class EmprestimoRelatorio:
    """Linha do relatorio com juncao entre emprestimos, livros e usuarios."""
    id: int
    livro: str
    usuario: str
    data_emprestimo: datetime
    data_prevista: datetime
    data_devolucao: Optional[datetime]
    status: str
    situacao: str = ""