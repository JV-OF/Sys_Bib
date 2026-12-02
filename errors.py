"""Excecoes de dominio do sistema."""


class BibliotecaError(Exception):
    """Base para todas as excecoes do sistema."""


class PersistenciaError(BibliotecaError):
    """Erro de banco de dados (conexao, SQL, violacao de constraint)."""


class RegraNegocioError(BibliotecaError):
    """Violacao de uma regra de negocio (RN01 a RN07)."""


class NaoEncontradoError(RegraNegocioError):
    """Registro procurado nao existe."""