import tkinter as tk
from tkinter import messagebox
import importlib
import sys
import os

# Asegurar que la carpeta 'juegos' esté en el path
sys.path.append(os.path.join(os.path.dirname(__file__), "juegos"))

class MenuMinijuegos:
    def __init__(self, root):
        self.root = root
        self.root.title("🎮 Menú de Minijuegos")
        self.root.geometry("600x500")
        self.root.configure(bg="#2C3E50")

        # Título
        tk.Label(root, text="🎮 MENÚ DE MINIJUEGOS 🎮", font=("Arial", 28, "bold"),
                 bg="#2C3E50", fg="#ECF0F1").pack(pady=30)

        tk.Label(root, text="Selecciona un juego para comenzar", font=("Arial", 12),
                 bg="#2C3E50", fg="#BDC3C7").pack(pady=10)

        frame_botones = tk.Frame(root, bg="#2C3E50")
        frame_botones.pack(pady=20)

        # Lista de juegos
        self.juegos = [
            {"nombre": "🧩 Laberinto", "modulo": "laberinto", "color": "#E74C3C"},
            {"nombre": "🐍 Snake", "modulo": "snake", "color": "#27AE60"},
            {"nombre": "🎴 Match", "modulo": "match", "color": "#3498DB"},
            {"nombre": "⭕ Tres en Raya", "modulo": "raya", "color": "#9B59B6"}
        ]

        for juego in self.juegos:
            btn = tk.Button(frame_botones, text=juego["nombre"], font=("Arial", 16, "bold"),
                            bg=juego["color"], fg="white", width=20, height=2,
                            command=lambda j=juego: self.ejecutar_juego(j["modulo"]))
            btn.pack(pady=10)

        # Botón salir
        tk.Button(root, text="❌ Salir", font=("Arial", 12, "bold"),
                  bg="#95A5A6", fg="white", width=15, command=root.quit).pack(pady=20)

    def ejecutar_juego(self, modulo_nombre):
        try:
            juego = importlib.import_module(modulo_nombre)
            juego.iniciar_juego()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo iniciar el juego:\n{str(e)}")

if __name__ == "__main__":
    root = tk.Tk()
    app = MenuMinijuegos(root)
    root.mainloop()