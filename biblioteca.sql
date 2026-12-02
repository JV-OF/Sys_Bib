-- Sistema de Biblioteca - Estrutura do Banco

DROP DATABASE IF EXISTS biblioteca;
CREATE DATABASE biblioteca
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE biblioteca;

---------------------
-- Tabela: livros
---------------------

CREATE TABLE livros (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    titulo      VARCHAR(200) NOT NULL,
    autor       VARCHAR(150) NULL,
    isbn        VARCHAR(20)  NULL,
    ano         INT          NULL,
    disponivel  BOOLEAN      NOT NULL DEFAULT TRUE,
    criado_em   DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uq_livros_isbn UNIQUE (isbn)
) ENGINE=InnoDB;

CREATE INDEX idx_livros_titulo ON livros (titulo);

---------------------
-- Tabela: usuarios
---------------------

CREATE TABLE usuarios (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    nome        VARCHAR(150) NOT NULL,
    email       VARCHAR(150) NOT NULL,
    telefone    VARCHAR(20)  NULL,
    ativo       BOOLEAN      NOT NULL DEFAULT TRUE,
    criado_em   DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uq_usuarios_email UNIQUE (email)
) ENGINE=InnoDB;

---------------------
-- Tabela: emprestimos
---------------------

CREATE TABLE emprestimos (
    id               INT AUTO_INCREMENT PRIMARY KEY,
    livro_id         INT      NOT NULL,
    usuario_id       INT      NOT NULL,
    data_emprestimo  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    data_prevista    DATETIME NOT NULL,
    data_devolucao   DATETIME NULL,
    status           ENUM('emprestado','devolvido') NOT NULL DEFAULT 'emprestado',
    CONSTRAINT fk_emprestimos_livro
        FOREIGN KEY (livro_id) REFERENCES livros(id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_emprestimos_usuario
        FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
        ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB;

CREATE INDEX idx_emprestimos_livro   ON emprestimos (livro_id);
CREATE INDEX idx_emprestimos_usuario ON emprestimos (usuario_id);
CREATE INDEX idx_emprestimos_status  ON emprestimos (status);

-- ------------------------------------------------------------
-- Stored procedure: sp_devolver_livro
-- Recebe o id do emprestimo, marca a devolucao e libera o livro.
-- Executa duas operacoes dentro de uma transacao.
-- ------------------------------------------------------------

DELIMITER //

CREATE PROCEDURE sp_devolver_livro (IN p_emprestimo_id INT)
BEGIN
    DECLARE v_status    VARCHAR(20);
    DECLARE v_livro_id  INT;

    -- Trata erro generico e faz rollback
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;

    START TRANSACTION;

    SELECT status, livro_id
      INTO v_status, v_livro_id
      FROM emprestimos
     WHERE id = p_emprestimo_id
     FOR UPDATE;

    IF v_status IS NULL THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Emprestimo nao encontrado.';
    END IF;

    IF v_status = 'devolvido' THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Emprestimo ja foi devolvido.';
    END IF;

    UPDATE emprestimos
       SET data_devolucao = NOW(),
           status         = 'devolvido'
     WHERE id = p_emprestimo_id;

    UPDATE livros
       SET disponivel = TRUE
     WHERE id = v_livro_id;

    COMMIT;
END //

DELIMITER ;

-- ------------------------------------------------------------
-- Carga inicial (opcional, util para testes)
-- ------------------------------------------------------------
INSERT INTO livros (titulo, autor, isbn, ano) VALUES
    ('Dom Casmurro',            'Machado de Assis',       '9788535910663', 1899),
    ('Grande Sertao: Veredas',  'Joao Guimaraes Rosa',    '9788520925566', 1956),
    ('A Hora da Estrela',       'Clarice Lispector',      '9788532507682', 1977);

INSERT INTO usuarios (nome, email, telefone) VALUES
    ('Ana Silva',   'ana.silva@exemplo.com',   '31999990001'),
    ('Bruno Costa', 'bruno.costa@exemplo.com', '31999990002');