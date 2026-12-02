"""Aba de CRUD de usuarios."""

import tkinter as tk
from tkinter import ttk, messagebox

import services
from errors import BibliotecaError


class UsuariosTab(ttk.Frame):
    def __init__(self, master):
        super().__init__(master)
        self._build()
        self.refresh()

    def _build(self):
        form = ttk.LabelFrame(self, text="Dados do usuario", padding=8)
        form.pack(fill="x", padx=8, pady=(8, 4))

        ttk.Label(form, text="Nome:").grid(row=0, column=0, sticky="e")
        self.nome_var = tk.StringVar()
        ttk.Entry(form, textvariable=self.nome_var, width=42).grid(
            row=0, column=1, sticky="we", padx=4)

        ttk.Label(form, text="E-mail:").grid(row=0, column=2, sticky="e")
        self.email_var = tk.StringVar()
        ttk.Entry(form, textvariable=self.email_var, width=32).grid(
            row=0, column=3, sticky="we", padx=4)

        ttk.Label(form, text="Telefone:").grid(row=1, column=0, sticky="e")
        self.telefone_var = tk.StringVar()
        ttk.Entry(form, textvariable=self.telefone_var, width=20).grid(
            row=1, column=1, sticky="w", padx=4)

        self.ativo_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(form, text="Ativo", variable=self.ativo_var).grid(
            row=1, column=2, columnspan=2, sticky="w", padx=4)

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

        cols = ("id", "nome", "email", "telefone", "ativo")
        self.tree = ttk.Treeview(self, columns=cols, show="headings", height=15)
        headers = {
            "id": "ID", "nome": "Nome", "email": "E-mail",
            "telefone": "Telefone", "ativo": "Ativo",
        }
        for c in cols:
            self.tree.heading(c, text=headers[c])
        self.tree.column("id", width=50, anchor="center")
        self.tree.column("nome", width=260)
        self.tree.column("email", width=260)
        self.tree.column("telefone", width=150)
        self.tree.column("ativo", width=80, anchor="center")
        self.tree.pack(fill="both", expand=True, padx=8, pady=(4, 8))
        self.tree.bind("<<TreeviewSelect>>", self._on_select)

    def refresh(self):
        filtro = self.filtro_var.get().strip() or None
        try:
            usuarios = services.listar_usuarios(filtro)
        except BibliotecaError as e:
            messagebox.showerror("Erro", str(e), parent=self)
            return
        except Exception as e:
            messagebox.showerror("Erro inesperado", str(e), parent=self)
            return
        self.tree.delete(*self.tree.get_children())
        for u in usuarios:
            self.tree.insert("", "end", iid=str(u.id), values=(
                u.id, u.nome, u.email, u.telefone or "",
                "Sim" if u.ativo else "Nao",
            ))

    def _on_select(self, event):
        sel = self.tree.selection()
        if not sel:
            return
        values = self.tree.item(sel[0], "values")
        self.nome_var.set(values[1])
        self.email_var.set(values[2])
        self.telefone_var.set(values[3])
        self.ativo_var.set(values[4] == "Sim")

    def _limpar(self):
        self.nome_var.set("")
        self.email_var.set("")
        self.telefone_var.set("")
        self.ativo_var.set(True)
        for iid in self.tree.selection():
            self.tree.selection_remove(iid)

    def _limpar_filtro(self):
        self.filtro_var.set("")
        self.refresh()

    def _cadastrar(self):
        try:
            services.cadastrar_usuario(
                self.nome_var.get(), self.email_var.get(),
                self.telefone_var.get(),
            )
            messagebox.showinfo("Sucesso", "Usuario cadastrado.", parent=self)
            self._limpar()
            self.refresh()
        except BibliotecaError as e:
            messagebox.showerror("Erro", str(e), parent=self)
        except Exception as e:
            messagebox.showerror("Erro inesperado", str(e), parent=self)

    def _atualizar(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Atencao", "Selecione um usuario na lista.", parent=self)
            return
        try:
            services.atualizar_usuario(
                int(sel[0]), self.nome_var.get(), self.email_var.get(),
                self.telefone_var.get(), self.ativo_var.get(),
            )
            messagebox.showinfo("Sucesso", "Usuario atualizado.", parent=self)
            self.refresh()
        except BibliotecaError as e:
            messagebox.showerror("Erro", str(e), parent=self)
        except Exception as e:
            messagebox.showerror("Erro inesperado", str(e), parent=self)

    def _remover(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Atencao", "Selecione um usuario na lista.", parent=self)
            return
        if not messagebox.askyesno("Confirmar", "Remover o usuario selecionado?", parent=self):
            return
        try:
            services.remover_usuario(int(sel[0]))
            messagebox.showinfo("Sucesso", "Usuario removido.", parent=self)
            self._limpar()
            self.refresh()
        except BibliotecaError as e:
            messagebox.showerror("Erro", str(e), parent=self)
        except Exception as e:
            messagebox.showerror("Erro inesperado", str(e), parent=self)