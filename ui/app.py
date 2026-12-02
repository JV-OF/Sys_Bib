"""Janela principal com as abas do sistema."""

import tkinter as tk
from tkinter import ttk

from ui.livros_tab import LivrosTab
from ui.usuarios_tab import UsuariosTab
from ui.emprestimos_tab import EmprestimosTab
from ui.relatorio_tab import RelatorioTab


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Sistema de Biblioteca")

        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=8, pady=8)

        self.livros_tab = LivrosTab(self.notebook)
        self.usuarios_tab = UsuariosTab(self.notebook)
        self.emprestimos_tab = EmprestimosTab(self.notebook)
        self.relatorio_tab = RelatorioTab(self.notebook)

        self.notebook.add(self.livros_tab, text="Livros")
        self.notebook.add(self.usuarios_tab, text="Usuarios")
        self.notebook.add(self.emprestimos_tab, text="Emprestimos")
        self.notebook.add(self.relatorio_tab, text="Relatorio")

        self.notebook.bind("<<NotebookTabChanged>>", self._on_tab_changed)

        # Calcula o tamanho necessario apos montar os widgets
        self.update_idletasks()
        largura, altura = self._tamanho_minimo()
        self.geometry(f"{largura}x{altura}")
        self.minsize(largura, altura)

    def _tamanho_minimo(self):
        """Maior largura/altura requisitada entre todas as abas."""
        largura = 0
        altura = 0
        for tab in (
            self.livros_tab, self.usuarios_tab,
            self.emprestimos_tab, self.relatorio_tab,
        ):
            tab.update_idletasks()
            largura = max(largura, tab.winfo_reqwidth())
            altura = max(altura, tab.winfo_reqheight())
        # Margem de seguranca para paddings e barra de titulo
        return largura + 40, altura + 80

    def _on_tab_changed(self, event):
        try:
            current = self.notebook.nametowidget(self.notebook.select())
            if hasattr(current, "refresh"):
                current.refresh()
        except Exception:
            pass