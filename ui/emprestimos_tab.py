"""Aba de registro de emprestimos e devolucoes."""

import tkinter as tk
from tkinter import ttk, messagebox

import services
from config import PRAZO_DIAS
from errors import BibliotecaError


class EmprestimosTab(ttk.Frame):
    def __init__(self, master):
        super().__init__(master)
        self._livros = []     # Livro disponiveis
        self._usuarios = []   # Usuario ativos
        self._build()
        self.refresh()

    def _build(self):
        selecao = ttk.Frame(self)
        selecao.pack(fill="x", padx=8, pady=(8, 4))

        # ---- Livro ----
        frame_livro = ttk.LabelFrame(selecao, text="Livro disponivel", padding=6)
        frame_livro.pack(side="left", fill="both", expand=True, padx=(0, 4))

        ttk.Label(frame_livro, text="Buscar:").pack(anchor="w")
        self.busca_livro_var = tk.StringVar()
        self.busca_livro_var.trace_add(
            "write", lambda *a: self._filtrar_livros()
        )
        ttk.Entry(frame_livro, textvariable=self.busca_livro_var).pack(
            fill="x", pady=(0, 4))

        self.tree_livros = ttk.Treeview(
            frame_livro, columns=("id", "titulo"), show="headings", height=6
        )
        self.tree_livros.heading("id", text="ID")
        self.tree_livros.heading("titulo", text="Titulo")
        self.tree_livros.column("id", width=50, anchor="center")
        self.tree_livros.column("titulo", width=260)
        self.tree_livros.pack(fill="both", expand=True)

        # ---- Usuario ----
        frame_usuario = ttk.LabelFrame(selecao, text="Usuario ativo", padding=6)
        frame_usuario.pack(side="left", fill="both", expand=True, padx=(4, 0))

        ttk.Label(frame_usuario, text="Buscar:").pack(anchor="w")
        self.busca_usuario_var = tk.StringVar()
        self.busca_usuario_var.trace_add(
            "write", lambda *a: self._filtrar_usuarios()
        )
        ttk.Entry(frame_usuario, textvariable=self.busca_usuario_var).pack(
            fill="x", pady=(0, 4))

        self.tree_usuarios = ttk.Treeview(
            frame_usuario, columns=("id", "nome"), show="headings", height=6
        )
        self.tree_usuarios.heading("id", text="ID")
        self.tree_usuarios.heading("nome", text="Nome")
        self.tree_usuarios.column("id", width=50, anchor="center")
        self.tree_usuarios.column("nome", width=260)
        self.tree_usuarios.pack(fill="both", expand=True)

        # ---- Botao registrar ----
        botao_frame = ttk.Frame(self)
        botao_frame.pack(fill="x", padx=8, pady=4)
        ttk.Label(
            botao_frame, text=f"Prazo padrao: {PRAZO_DIAS} dias"
        ).pack(side="left")
        ttk.Button(
            botao_frame, text="Registrar emprestimo", command=self._registrar
        ).pack(side="right")

        # ---- Emprestimos em andamento ----
        ativos = ttk.LabelFrame(self, text="Emprestimos em andamento", padding=8)
        ativos.pack(fill="both", expand=True, padx=8, pady=(4, 8))

        cols = ("id", "livro", "usuario", "data_emprestimo",
                "data_prevista", "situacao")
        self.tree = ttk.Treeview(ativos, columns=cols, show="headings", height=10)
        headers = {
            "id": "ID", "livro": "Livro", "usuario": "Usuario",
            "data_emprestimo": "Emprestado em",
            "data_prevista": "Devolver ate",
            "situacao": "Situacao",
        }
        for c in cols:
            self.tree.heading(c, text=headers[c])
        self.tree.column("id", width=50, anchor="center")
        self.tree.column("livro", width=250)
        self.tree.column("usuario", width=180)
        self.tree.column("data_emprestimo", width=150, anchor="center")
        self.tree.column("data_prevista", width=120, anchor="center")
        self.tree.column("situacao", width=100, anchor="center")
        self.tree.tag_configure("atrasado", foreground="#b00020")
        self.tree.pack(fill="both", expand=True)

        ttk.Button(
            ativos, text="Devolver selecionado", command=self._devolver
        ).pack(pady=(6, 0))

    def _fmt(self, dt, com_hora=True):
        if not dt:
            return ""
        return dt.strftime("%d/%m/%Y %H:%M") if com_hora else dt.strftime("%d/%m/%Y")

    def refresh(self):
        try:
            livros = services.listar_livros()
            usuarios = services.listar_usuarios()
            relatorio = services.relatorio_emprestimos()
        except BibliotecaError as e:
            messagebox.showerror("Erro", str(e), parent=self)
            return
        except Exception as e:
            messagebox.showerror("Erro inesperado", str(e), parent=self)
            return

        self._livros = [l for l in livros if l.disponivel]
        self._usuarios = [u for u in usuarios if u.ativo]
        self._filtrar_livros()
        self._filtrar_usuarios()

        self.tree.delete(*self.tree.get_children())
        for r in relatorio:
            if r.status != "emprestado":
                continue
            tags = ("atrasado",) if r.situacao == "Atrasado" else ()
            self.tree.insert("", "end", iid=str(r.id), tags=tags, values=(
                r.id, r.livro, r.usuario,
                self._fmt(r.data_emprestimo),
                self._fmt(r.data_prevista, com_hora=False),
                r.situacao,
            ))

    def _filtrar_livros(self):
        termo = self.busca_livro_var.get().strip().lower()
        self.tree_livros.delete(*self.tree_livros.get_children())
        for l in self._livros:
            if (
                not termo
                or termo in (l.titulo or "").lower()
                or termo == str(l.id)
            ):
                self.tree_livros.insert(
                    "", "end", iid=str(l.id), values=(l.id, l.titulo)
                )

    def _filtrar_usuarios(self):
        termo = self.busca_usuario_var.get().strip().lower()
        self.tree_usuarios.delete(*self.tree_usuarios.get_children())
        for u in self._usuarios:
            if (
                not termo
                or termo in (u.nome or "").lower()
                or termo == str(u.id)
            ):
                self.tree_usuarios.insert(
                    "", "end", iid=str(u.id), values=(u.id, u.nome)
                )

    def _registrar(self):
        sel_livro = self.tree_livros.selection()
        sel_usuario = self.tree_usuarios.selection()
        if not sel_livro or not sel_usuario:
            messagebox.showwarning(
                "Atencao",
                "Selecione um livro disponivel e um usuario ativo.",
                parent=self,
            )
            return
        livro_id = int(sel_livro[0])
        usuario_id = int(sel_usuario[0])
        try:
            services.registrar_emprestimo(livro_id, usuario_id)
            messagebox.showinfo("Sucesso", "Emprestimo registrado.", parent=self)
            self.refresh()
        except BibliotecaError as e:
            messagebox.showerror("Erro", str(e), parent=self)
        except Exception as e:
            messagebox.showerror("Erro inesperado", str(e), parent=self)

    def _devolver(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning(
                "Atencao", "Selecione um emprestimo.", parent=self
            )
            return
        emp_id = int(sel[0])
        if not messagebox.askyesno(
            "Confirmar", "Registrar a devolucao deste emprestimo?", parent=self
        ):
            return
        try:
            services.devolver_livro(emp_id)
            messagebox.showinfo("Sucesso", "Devolucao registrada.", parent=self)
            self.refresh()
        except BibliotecaError as e:
            messagebox.showerror("Erro", str(e), parent=self)
        except Exception as e:
            messagebox.showerror("Erro inesperado", str(e), parent=self)