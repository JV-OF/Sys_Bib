"""Aba de CRUD de livros."""

import tkinter as tk
from tkinter import ttk, messagebox

import services
from errors import BibliotecaError


class LivrosTab(ttk.Frame):
    def __init__(self, master):
        super().__init__(master)
        self._build()
        self.refresh()

    def _build(self):
        form = ttk.LabelFrame(self, text="Dados do livro", padding=8)
        form.pack(fill="x", padx=8, pady=(8, 4))

        ttk.Label(form, text="Titulo:").grid(row=0, column=0, sticky="e")
        self.titulo_var = tk.StringVar()
        ttk.Entry(form, textvariable=self.titulo_var, width=42).grid(
            row=0, column=1, sticky="we", padx=4)

        ttk.Label(form, text="Autor:").grid(row=0, column=2, sticky="e")
        self.autor_var = tk.StringVar()
        ttk.Entry(form, textvariable=self.autor_var, width=30).grid(
            row=0, column=3, sticky="we", padx=4)

        ttk.Label(form, text="ISBN:").grid(row=1, column=0, sticky="e")
        self.isbn_var = tk.StringVar()
        ttk.Entry(form, textvariable=self.isbn_var, width=22).grid(
            row=1, column=1, sticky="w", padx=4)

        ttk.Label(form, text="Ano:").grid(row=1, column=2, sticky="e")
        self.ano_var = tk.StringVar()
        ttk.Entry(form, textvariable=self.ano_var, width=10).grid(
            row=1, column=3, sticky="w", padx=4)

        form.columnconfigure(1, weight=1)

        botoes = ttk.Frame(self)
        botoes.pack(fill="x", padx=8, pady=4)
        ttk.Button(botoes, text="Cadastrar", command=self._cadastrar).pack(side="left", padx=2)
        ttk.Button(botoes, text="Atualizar", command=self._atualizar).pack(side="left", padx=2)
        ttk.Button(botoes, text="Remover", command=self._remover).pack(side="left", padx=2)
        ttk.Button(botoes, text="Limpar", command=self._limpar).pack(side="left", padx=2)

        busca = ttk.Frame(self)
        busca.pack(fill="x", padx=8, pady=4)
        ttk.Label(busca, text="Buscar:").pack(side="left")
        self.filtro_var = tk.StringVar()
        ttk.Entry(busca, textvariable=self.filtro_var, width=32).pack(side="left", padx=4)
        ttk.Button(busca, text="Filtrar", command=self.refresh).pack(side="left", padx=2)
        ttk.Button(busca, text="Limpar filtro", command=self._limpar_filtro).pack(side="left", padx=2)

        cols = ("id", "titulo", "autor", "isbn", "ano", "disponivel")
        self.tree = ttk.Treeview(self, columns=cols, show="headings", height=15)
        headers = {
            "id": "ID", "titulo": "Titulo", "autor": "Autor",
            "isbn": "ISBN", "ano": "Ano", "disponivel": "Disponivel",
        }
        for c in cols:
            self.tree.heading(c, text=headers[c])
        self.tree.column("id", width=50, anchor="center")
        self.tree.column("titulo", width=280)
        self.tree.column("autor", width=200)
        self.tree.column("isbn", width=140)
        self.tree.column("ano", width=70, anchor="center")
        self.tree.column("disponivel", width=100, anchor="center")
        self.tree.pack(fill="both", expand=True, padx=8, pady=(4, 8))
        self.tree.bind("<<TreeviewSelect>>", self._on_select)

    def refresh(self):
        filtro = self.filtro_var.get().strip() or None
        try:
            livros = services.listar_livros(filtro)
        except BibliotecaError as e:
            messagebox.showerror("Erro", str(e), parent=self)
            return
        except Exception as e:
            messagebox.showerror("Erro inesperado", str(e), parent=self)
            return
        self.tree.delete(*self.tree.get_children())
        for l in livros:
            self.tree.insert("", "end", iid=str(l.id), values=(
                l.id, l.titulo, l.autor or "", l.isbn or "",
                "" if l.ano is None else l.ano,
                "Sim" if l.disponivel else "Nao",
            ))

    def _on_select(self, event):
        sel = self.tree.selection()
        if not sel:
            return
        values = self.tree.item(sel[0], "values")
        self.titulo_var.set(values[1])
        self.autor_var.set(values[2])
        self.isbn_var.set(values[3])
        self.ano_var.set(values[4])

    def _limpar(self):
        self.titulo_var.set("")
        self.autor_var.set("")
        self.isbn_var.set("")
        self.ano_var.set("")
        for iid in self.tree.selection():
            self.tree.selection_remove(iid)

    def _limpar_filtro(self):
        self.filtro_var.set("")
        self.refresh()

    def _ler_ano(self):
        s = self.ano_var.get().strip()
        if not s:
            return None, True
        try:
            return int(s), True
        except ValueError:
            messagebox.showerror("Erro", "Ano deve ser um numero inteiro.", parent=self)
            return None, False

    def _cadastrar(self):
        ano, ok = self._ler_ano()
        if not ok:
            return
        try:
            services.cadastrar_livro(
                self.titulo_var.get(), self.autor_var.get(),
                self.isbn_var.get(), ano,
            )
            messagebox.showinfo("Sucesso", "Livro cadastrado.", parent=self)
            self._limpar()
            self.refresh()
        except BibliotecaError as e:
            messagebox.showerror("Erro", str(e), parent=self)
        except Exception as e:
            messagebox.showerror("Erro inesperado", str(e), parent=self)

    def _atualizar(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Atencao", "Selecione um livro na lista.", parent=self)
            return
        ano, ok = self._ler_ano()
        if not ok:
            return
        try:
            services.atualizar_livro(
                int(sel[0]), self.titulo_var.get(), self.autor_var.get(),
                self.isbn_var.get(), ano,
            )
            messagebox.showinfo("Sucesso", "Livro atualizado.", parent=self)
            self.refresh()
        except BibliotecaError as e:
            messagebox.showerror("Erro", str(e), parent=self)
        except Exception as e:
            messagebox.showerror("Erro inesperado", str(e), parent=self)

    def _remover(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Atencao", "Selecione um livro na lista.", parent=self)
            return
        if not messagebox.askyesno("Confirmar", "Remover o livro selecionado?", parent=self):
            return
        try:
            services.remover_livro(int(sel[0]))
            messagebox.showinfo("Sucesso", "Livro removido.", parent=self)
            self._limpar()
            self.refresh()
        except BibliotecaError as e:
            messagebox.showerror("Erro", str(e), parent=self)
        except Exception as e:
            messagebox.showerror("Erro inesperado", str(e), parent=self)