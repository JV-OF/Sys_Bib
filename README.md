# Sistema de Biblioteca

Sistema desktop para gestão de acervo, usuários e empréstimos de livros, trabalho da disciplina de Banco de Dados II. Interface gráfica nativa em Tkinter, persistência em MariaDB/MySQL, app local sem dependência de rede externa.

## Sumário

- [Funcionalidades](#funcionalidades)
- [Requisitos](#requisitos)
- [Instalação](#instalação)
- [Execução](#execução)
- [Uso](#uso)
- [Estrutura do projeto](#estrutura-do-projeto)
- [Notas técnicas](#notas-técnicas)

## Funcionalidades

- Cadastro, consulta, atualização e remoção de livros e usuarios.
- Registro de empréstimo com validação de disponibilidade do livro e atividade do usuário.
- Devolução de empréstimo via stored procedure.
- Relatório de empréstimos com junção entre as tabelas `emprestimos`, `livros` e `usuarios`.
- Situação do empréstimo calculada dinamicamente: `Regular` ou `Atrasado` conforme a data prevista de devolução.
- Busca por ID ou nome/título nas listas de seleção de empréstimo.
- Bloqueio de remoção de livros ou usuários com empréstimo ativo.

## Requisitos

- Python 3.11 ou superior (testado com 3.14).
- MariaDB 10.5 ou superior (testado com 13.1). MySQL 8 também funciona.
- Linux, Windows ou macOS.

Dependência Python:

- `mysql-connector-python`

## Instalação

### 1. Banco de dados

Instale o MariaDB conforme a distribuição:

**Arch**

```bash
sudo pacman -S mariadb
sudo mariadb-install-db --user=mysql --basedir=/usr --datadir=/var/lib/mysql
sudo systemctl enable --now mariadb
```

**Ubuntu / Debian**

```bash
sudo apt install mariadb-server
sudo systemctl enable --now mariadb
```

**Windows** - instale o MySQL Community Server ou use o XAMPP (opção "MySQL" apenas).

### 2. Criar usuário e banco

Abra o terminal admin:

```bash
sudo mariadb
```

E execute, substituindo `SUA_SENHA` por uma senha de sua escolha:

```sql
CREATE DATABASE biblioteca CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'biblioteca_app'@'localhost' IDENTIFIED BY 'SUA_SENHA';
GRANT ALL PRIVILEGES ON biblioteca.* TO 'biblioteca_app'@'localhost';
FLUSH PRIVILEGES;
EXIT;
```

### 3. Carregar o esquema

A partir da raiz do projeto:

```bash
sudo mariadb < biblioteca.sql
```

Isso cria as tabelas, a stored procedure `sp_devolver_livro` e uma carga inicial com três livros e dois usuários para teste.

> **Atenção:** o script começa com `DROP DATABASE IF EXISTS biblioteca;`, o que apaga o banco antes de recriar. Não rode novamente se já houver dados que queira preservar.

### 4. Ambiente Python

```bash
python -m venv .venv

# Linux / macOS
source .venv/bin/activate
# ou, se o shell for fish:
source .venv/bin/activate.fish

# Windows (PowerShell)
.venv\Scripts\Activate.ps1

pip install mysql-connector-python
```

### 5. Configurar credenciais

Edite `config.py` e ajuste o campo `password` com a mesma senha usada no passo 2:

```python
DB_CONFIG = {
    "host": "localhost",
    "user": "biblioteca_app",
    "password": "SUA_SENHA",
    "database": "biblioteca",
}
```

## Execução

Com o MariaDB ativo e o venv ativado:

```bash
python main.py
```

Se preferir não ativar o venv:

```bash
.venv/bin/python main.py
```

A janela abre com quatro abas: **Livros**, **Usuários**, **Empréstimos** e **Relatório**.

## Uso

**Livros** - preencha o formulário e clique em **Cadastrar**. Selecione uma linha da lista para editar ou remover. O campo de busca filtra por título ou autor.

**Usuários** - mesmo fluxo. O checkbox **Ativo** controla se o usuário pode tomar empréstimo.

**Empréstimos** - use os campos de busca para localizar um livro disponível e um usuário ativo. Selecione um de cada e clique em **Registrar empréstimo**. Empréstimos em andamento aparecem abaixo, com a coluna **Situação** indicando `Regular` ou `Atrasado` (em vermelho). Para devolver, selecione o empréstimo e clique em **Devolver selecionado**.

**Relatório** - mostra todos os empréstimos (ativos e devolvidos), com o nome do livro, do usuário e as datas. Empréstimos atrasados aparecem em vermelho. Empréstimos devolvidos podem ser excluídos pelo botão **Excluir selecionado**; empréstimos ativos são bloqueados.

## Estrutura do projeto

```
Sys_Bib/
├── main.py               Ponto de entrada da aplicação
├── config.py             Configuração de conexão e constantes
├── db.py                 Conexão e gerenciador de transações
├── errors.py             Exceções de domínio
├── models.py             Dataclasses de domínio
├── repositories.py       Todo o SQL do sistema
├── services.py           Regras de negócio e controle de transação
├── biblioteca.sql        Esquema do banco e stored procedure
└── ui/
    ├── __init__.py
    ├── app.py            Janela principal com as abas
    ├── livros_tab.py     Aba de CRUD de livros
    ├── usuarios_tab.py   Aba de CRUD de usuários
    ├── emprestimos_tab.py Aba de empréstimos e devoluções
    └── relatorio_tab.py  Aba do relatório com JOIN
```

A arquitetura é em camadas:

- `ui/` só conhece `services`.
- `services.py` só conhece `repositories`, `models` e `db`.
- `repositories.py` só conhece `db`, `models` e `errors`.
- `db.py` é a única camada que importa `mysql.connector`.

Nenhuma tela contém SQL. Nenhum repositório contém código de interface.

## Notas técnicas

### SGBD

MariaDB foi escolhido por ser o pacote oficial nos repositórios do Arch/CachyOS (SO que uso atualmente), ter compatibilidade total com MySQL e suportar stored procedures nativamente.

### Transações

O serviço de registro de empréstimo (`services.registrar_emprestimo`) abre uma transação que cobre a validação do livro e do usuário, a inserção do empréstimo e a atualização da disponibilidade do livro. Se qualquer etapa falhar, tudo é revertido via rollback.

A função de devolução usa `db.consulta()` e não `db.transacao()`, porque a stored procedure `sp_devolver_livro` gerencia sua própria transação internamente (`START TRANSACTION` + `COMMIT` + handler de erro com rollback). Chamar a procedure dentro de uma transação externa faria o `START TRANSACTION` interno disparar um commit implícito na transação externa.

### Stored procedure

`sp_devolver_livro` recebe um parâmetro inteiro (`p_emprestimo_id`), valida que o empréstimo existe e ainda não foi devolvido, atualiza `emprestimos.data_devolucao` e `emprestimos.status`, e atualiza `livros.disponivel` para `TRUE`. Erros de negócio são sinalizados com `SIGNAL SQLSTATE '45000'` e traduzidos em `RegraNegocioError` na camada Python.

### Consulta com junção

O relatório usa `JOIN` entre `emprestimos`, `livros` e `usuarios`, e calcula a coluna `situacao` com um `CASE`:

```sql
CASE
    WHEN e.status = 'devolvido' THEN '-'
    WHEN e.data_prevista < NOW() THEN 'Atrasado'
    ELSE 'Regular'
END AS situacao
```

### Tratamento de erros

Os erros do MariaDB são traduzidos em exceções de domínio em `repositories._traduzir_erro`:

- `1644` - `SIGNAL SQLSTATE '45000'` da stored procedure.
- `1062` - violação de `UNIQUE` (email ou ISBN).
- `1451` - tentativa de deletar registro referenciado.
- `1452` - tentativa de inserir referência inexistente.

A interface captura `BibliotecaError` e exibe a mensagem em `messagebox`.

## Autor

Trabalho da disciplina de Banco de Dados II - 2026/2.
