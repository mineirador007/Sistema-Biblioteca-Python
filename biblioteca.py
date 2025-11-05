import tkinter as tk
from tkinter import messagebox, simpledialog, scrolledtext
import sqlite3

class Livro:
    def __init__(self, titulo, autor, isbn, disponivel=1):
        self.titulo = titulo
        self.autor = autor
        self.isbn = isbn
        self.disponivel = disponivel

    def __str__(self):
        status = "Disponível" if self.disponivel else "Emprestado"
        return f"Título: {self.titulo}, Autor: {self.autor}, ISBN: {self.isbn}, Status: {status}"

class Biblioteca:
    def __init__(self):
        self.conn = sqlite3.connect('biblioteca.db')
        self.cursor = self.conn.cursor()
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS livros (
                isbn TEXT PRIMARY KEY,
                titulo TEXT NOT NULL,
                autor TEXT NOT NULL,
                disponivel INTEGER NOT NULL DEFAULT 1
            )
        ''')
        self.conn.commit()

    def fechar_conexao(self):
        self.conn.close()

    def adicionar_livro(self, titulo, autor, isbn):
        try:
            self.cursor.execute('INSERT INTO livros (isbn, titulo, autor) VALUES (?, ?, ?)', (isbn, titulo, autor))
            self.conn.commit()
            return f"Livro '{titulo}' adicionado com sucesso."
        except sqlite3.IntegrityError:
            return f"Erro: ISBN {isbn} já existe."

    def remover_livro(self, isbn):
        self.cursor.execute('DELETE FROM livros WHERE isbn = ?', (isbn,))
        if self.cursor.rowcount > 0:
            self.conn.commit()
            return f"Livro com ISBN {isbn} removido com sucesso."
        return f"Livro com ISBN {isbn} não encontrado."

    def emprestar_livro(self, isbn):
        self.cursor.execute('SELECT disponivel, titulo FROM livros WHERE isbn = ?', (isbn,))
        row = self.cursor.fetchone()
        if row:
            if row[0] == 1:
                self.cursor.execute('UPDATE livros SET disponivel = 0 WHERE isbn = ?', (isbn,))
                self.conn.commit()
                return f"Livro '{row[1]}' emprestado com sucesso."
            else:
                return f"Livro '{row[1]}' já está emprestado."
        return f"Livro com ISBN {isbn} não encontrado."

    def devolver_livro(self, isbn):
        self.cursor.execute('SELECT disponivel, titulo FROM livros WHERE isbn = ?', (isbn,))
        row = self.cursor.fetchone()
        if row:
            if row[0] == 0:
                self.cursor.execute('UPDATE livros SET disponivel = 1 WHERE isbn = ?', (isbn,))
                self.conn.commit()
                return f"Livro '{row[1]}' devolvido com sucesso."
            else:
                return f"Livro '{row[1]}' já está disponível."
        return f"Livro com ISBN {isbn} não encontrado."

    def listar_livros(self):
        self.cursor.execute('SELECT titulo, autor, isbn, disponivel FROM livros')
        rows = self.cursor.fetchall()
        if not rows:
            return "Nenhum livro na biblioteca."
        return "\n".join(str(Livro(row[0], row[1], row[2], row[3])) for row in rows)

    def buscar_livro(self, termo):
        self.cursor.execute('''
            SELECT titulo, autor, isbn, disponivel FROM livros
            WHERE LOWER(titulo) LIKE ? OR LOWER(autor) LIKE ?
        ''', (f'%{termo.lower()}%', f'%{termo.lower()}%'))
        rows = self.cursor.fetchall()
        if not rows:
            return "Nenhum livro encontrado."
        return "\n".join(str(Livro(row[0], row[1], row[2], row[3])) for row in rows)

class BibliotecaApp:
    def __init__(self, root):
        self.biblioteca = Biblioteca()
        self.root = root
        self.root.title("Sistema de Gerenciamento de Biblioteca")
        
        tk.Button(root, text="Adicionar Livro", command=self.adicionar_livro).pack(pady=5)
        tk.Button(root, text="Remover Livro", command=self.remover_livro).pack(pady=5)
        tk.Button(root, text="Emprestar Livro", command=self.emprestar_livro).pack(pady=5)
        tk.Button(root, text="Devolver Livro", command=self.devolver_livro).pack(pady=5)
        tk.Button(root, text="Listar Livros", command=self.listar_livros).pack(pady=5)
        tk.Button(root, text="Buscar Livro", command=self.buscar_livro).pack(pady=5)
        tk.Button(root, text="Sair", command=self.sair).pack(pady=5)
        
        self.output_text = scrolledtext.ScrolledText(root, wrap=tk.WORD, width=60, height=15)
        self.output_text.pack(pady=10)

    def adicionar_livro(self):
        titulo = simpledialog.askstring("Adicionar Livro", "Título:")
        if titulo is None: return
        autor = simpledialog.askstring("Adicionar Livro", "Autor:")
        if autor is None: return
        isbn = simpledialog.askstring("Adicionar Livro", "ISBN:")
        if isbn is None: return
        try:
            if not titulo or not autor or not isbn:
                raise ValueError("Campos obrigatórios não podem estar vazios.")
            msg = self.biblioteca.adicionar_livro(titulo, autor, isbn)
            self.output_text.insert(tk.END, msg + "\n")
        except ValueError as ve:
            messagebox.showerror("Erro", str(ve))

    def remover_livro(self):
        isbn = simpledialog.askstring("Remover Livro", "ISBN do livro a remover:")
        if isbn is None: return
        try:
            if not isbn:
                raise ValueError("ISBN não pode estar vazio.")
            msg = self.biblioteca.remover_livro(isbn)
            self.output_text.insert(tk.END, msg + "\n")
        except ValueError as ve:
            messagebox.showerror("Erro", str(ve))

    def emprestar_livro(self):
        isbn = simpledialog.askstring("Emprestar Livro", "ISBN do livro a emprestar:")
        if isbn is None: return
        try:
            if not isbn:
                raise ValueError("ISBN não pode estar vazio.")
            msg = self.biblioteca.emprestar_livro(isbn)
            self.output_text.insert(tk.END, msg + "\n")
        except ValueError as ve:
            messagebox.showerror("Erro", str(ve))

    def devolver_livro(self):
        isbn = simpledialog.askstring("Devolver Livro", "ISBN do livro a devolver:")
        if isbn is None: return
        try:
            if not isbn:
                raise ValueError("ISBN não pode estar vazio.")
            msg = self.biblioteca.devolver_livro(isbn)
            self.output_text.insert(tk.END, msg + "\n")
        except ValueError as ve:
            messagebox.showerror("Erro", str(ve))

    def listar_livros(self):
        msg = self.biblioteca.listar_livros()
        self.output_text.insert(tk.END, msg + "\n\n")

    def buscar_livro(self):
        termo = simpledialog.askstring("Buscar Livro", "Digite o título ou autor para buscar:")
        if termo is None: return
        try:
            if not termo:
                raise ValueError("Termo de busca não pode estar vazio.")
            msg = self.biblioteca.buscar_livro(termo)
            self.output_text.insert(tk.END, msg + "\n\n")
        except ValueError as ve:
            messagebox.showerror("Erro", str(ve))

    def sair(self):
        self.biblioteca.fechar_conexao()
        self.root.quit()

if __name__ == "__main__":
    root = tk.Tk()
    app = BibliotecaApp(root)
    root.mainloop()