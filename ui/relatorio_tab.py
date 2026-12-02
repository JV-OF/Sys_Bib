"""Aba de relatorio: consulta com juncao entre emprestimos, livros e usuarios."""

import tkinter as tk
from tkinter import ttk, messagebox

import services
from errors import BibliotecaError


class RelatorioTab(ttk.Frame):
    def __init__(self, master):
        super().__init__(master)
        self._build()
        self.refresh()

    def _build(self):
        topo = ttk.Frame(self)
        topo.pack(fill="x", padx=8, pady=(8, 4))
        ttk.Label(
            topo,
            text="Relatorio de emprestimos (JOIN livros x usuarios)",
        ).pack(side="left")
        ttk.Button(topo, text="Atualizar", command=self.refresh).pack(side="right")
        ttk.Button(
            topo, text="Excluir selecionado", command=self._remover
        ).pack(side="right", padx=(0, 6))

        cols = (
            "id", "livro", "usuario", "data_emprestimo",
            "data_prevista", "data_devolucao", "status", "situacao",
        )
        self.tree = ttk.Treeview(self, columns=cols, show="headings", height=20)
        headers = {
            "id": "ID", "livro": "Livro", "usuario": "Usuario",
            "data_emprestimo": "Emprestado em", "data_prevista": "Devolver ate",
            "data_devolucao": "Devolvido em", "status": "Status",
            "situacao": "Situacao",
        }
        for c in cols:
            self.tree.heading(c, text=headers[c])
        self.tree.column("id", width=50, anchor="center")
        self.tree.column("livro", width=220)
        self.tree.column("usuario", width=160)
        self.tree.column("data_emprestimo", width=140, anchor="center")
        self.tree.column("data_prevista", width=120, anchor="center")
        self.tree.column("data_devolucao", width=140, anchor="center")
        self.tree.column("status", width=100, anchor="center")
        self.tree.column("situacao", width=100, anchor="center")
        self.tree.tag_configure("atrasado", foreground="#b00020")
        self.tree.pack(fill="both", expand=True, padx=8, pady=(4, 8))

    def _fmt(self, dt, com_hora=True):
        if not dt:
            return "-"
        return dt.strftime("%d/%m/%Y %H:%M") if com_hora else dt.strftime("%d/%m/%Y")

    def refresh(self):
        try:
            relatorio = services.relatorio_emprestimos()
        except BibliotecaError as e:
            messagebox.showerror("Erro", str(e), parent=self)
            return
        except Exception as e:
            messagebox.showerror("Erro inesperado", str(e), parent=self)
            return
        self.tree.delete(*self.tree.get_children())
        for r in relatorio:
            tags = ("atrasado",) if r.situacao == "Atrasado" else ()
            self.tree.insert("", "end", values=(
                r.id, r.livro, r.usuario,
                self._fmt(r.data_emprestimo),
                self._fmt(r.data_prevista, com_hora=False),
                self._fmt(r.data_devolucao),
                r.status,
                r.situacao,
            ), tags=tags)

    def _remover(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning(
                "Atencao", "Selecione um emprestimo no relatorio.", parent=self
            )
            return
        emp_id = int(self.tree.item(sel[0], "values")[0])
        if not messagebox.askyesno(
            "Confirmar", "Excluir o emprestimo selecionado?", parent=self
        ):
            return
        try:
            services.remover_emprestimo(emp_id)
            messagebox.showinfo("Sucesso", "Emprestimo excluido.", parent=self)
            self.refresh()
        except BibliotecaError as e:
            messagebox.showerror("Erro", str(e), parent=self)
        except Exception as e:
            messagebox.showerror("Erro inesperado", str(e), parent=self)