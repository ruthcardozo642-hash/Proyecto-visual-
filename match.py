import tkinter as tk
from tkinter import messagebox
import random
import time
import os  # Necesario para verificar si existe el archivo de texto

# --- CONFIGURACIÓN ---
ARCHIVO_PUNTAJES = "puntajes_match.txt"

class MemoryMatchGame:
    def __init__(self, root):
        self.root = root
        self.root.title("Memory Match - Encuentra las Parejas")
        self.root.geometry("800x850")
        self.root.configure(bg="#0f1419")
        self.root.resizable(False, False)
        
        # Colores personalizados
        self.color_bg = "#0f1419"
        self.color_primary = "#00d4ff"
        self.color_secondary = "#16213e"
        self.color_accent = "#33fadf"
        self.color_success = "#27ae60"
        self.color_danger = "#e74c3c"
        
        # Variables del juego
        self.username = ""
        self.cards = []
        self.buttons = []
        self.revealed = []
        self.first_click = None
        self.second_click = None
        self.matches_found = 0
        self.total_matches = 0
        self.time_left = 40
        self.game_active = False
        self.comparing = False
        self.start_time = 0
        self.elapsed_time = 0
        self.timer_id = None
        
        # Emojis de frutas - 12 tarjetas (6 pares)
        self.fruits = ["🍎", "🍎", "🍊", "🍊", "🍌", "🍌", 
                       "🍇", "🍇", "🍓", "🍓", "🍉", "🍉"]
        
        self.show_login()
    
    def create_rounded_button(self, parent, text, command, bg_color, fg_color, width=20, height=2):
        """Crea un botón con estilo personalizado"""
        btn = tk.Button(parent, text=text, command=command,
                       font=("Arial", 11, "bold"), bg=bg_color, fg=fg_color,
                       padx=20, pady=10, cursor="hand2", 
                       activebackground=bg_color, activeforeground=fg_color,
                       relief="flat", bd=0, width=width, height=height)
        return btn
    
    def show_login(self):
        """Pantalla de inicio con ingreso de nombre de usuario"""
        self.clear_window()
        
        main_frame = tk.Frame(self.root, bg=self.color_bg)
        main_frame.pack(expand=True, fill="both")
        
        top_deco = tk.Frame(main_frame, bg=self.color_primary, height=5)
        top_deco.pack(fill="x")
        
        frame = tk.Frame(main_frame, bg=self.color_bg)
        frame.pack(expand=True, pady=40)
        
        title = tk.Label(frame, text="🎮 MEMORY MATCH", font=("Arial", 50, "bold"),
                        fg=self.color_primary, bg=self.color_bg)
        title.pack(pady=20)
        
        subtitle = tk.Label(frame, text="🍓 Encuentra las parejas de frutas 🍎", 
                           font=("Arial", 14), fg="#a0a0a0", bg=self.color_bg)
        subtitle.pack(pady=5)
        
        desc = tk.Label(frame, text="Tienes 40 segundos para completar todas las parejas", 
                       font=("Arial", 11), fg="#808080", bg=self.color_bg)
        desc.pack(pady=10)
        
        tk.Label(frame, text="", bg=self.color_bg).pack(pady=10)
        
        label = tk.Label(frame, text="👤 Ingresa tu nombre de usuario:", 
                        font=("Arial", 13, "bold"), fg=self.color_primary, bg=self.color_bg)
        label.pack(pady=15)
        
        entry_frame = tk.Frame(frame, bg=self.color_secondary, highlightbackground=self.color_primary,
                              highlightthickness=2)
        entry_frame.pack(pady=10)
        
        self.entry_username = tk.Entry(entry_frame, font=("Arial", 13), width=28,
                                       bg=self.color_secondary, fg=self.color_primary, 
                                       insertbackground=self.color_primary, bd=0, relief="flat")
        self.entry_username.pack(padx=10, pady=8)
        self.entry_username.focus()
        
        tk.Label(frame, text="", bg=self.color_bg).pack(pady=15)
        
        btn_start = self.create_rounded_button(frame, "▶ COMENZAR JUEGO", 
                                              self.start_game,
                                              self.color_primary, 
                                              self.color_bg)
        btn_start.pack(pady=20)
        
        self.entry_username.bind("<Return>", lambda e: self.start_game())
        
        bottom_deco = tk.Frame(main_frame, bg=self.color_accent, height=5)
        bottom_deco.pack(fill="x", side="bottom")
    
    def start_game(self):
        """Inicia el juego"""
        self.username = self.entry_username.get().strip()
        if not self.username:
            messagebox.showwarning("⚠️ Advertencia", "Por favor ingresa un nombre de usuario")
            return
        
        self.initialize_game()
        self.show_game()
    
    def initialize_game(self):
        """Inicializa las variables del juego"""
        self.cards = self.fruits.copy()
        random.shuffle(self.cards)
        self.revealed = [False] * len(self.cards)
        self.matches_found = 0
        self.total_matches = len(self.cards) // 2
        self.time_left = 40
        self.game_active = True
        self.first_click = None
        self.second_click = None
        self.comparing = False
        self.start_time = time.time()
        self.elapsed_time = 0
        self.timer_id = None
    
    def show_game(self):
        """Crea la interfaz del juego"""
        self.clear_window()
        
        main_frame = tk.Frame(self.root, bg=self.color_bg)
        main_frame.pack(fill="both", expand=True)
        
        top_deco = tk.Frame(main_frame, bg=self.color_primary, height=3)
        top_deco.pack(fill="x")
        
        top_frame = tk.Frame(main_frame, bg=self.color_secondary, height=100)
        top_frame.pack(fill="x", padx=0, pady=0)
        top_frame.pack_propagate(False)
        
        info_container = tk.Frame(top_frame, bg=self.color_secondary)
        info_container.pack(expand=True, fill="both", padx=20, pady=10)
        
        row1 = tk.Frame(info_container, bg=self.color_secondary)
        row1.pack(fill="x", pady=5)
        
        user_label = tk.Label(row1, text=f"👤 Jugador: {self.username}",
                             font=("Arial", 12, "bold"), fg=self.color_primary, 
                             bg=self.color_secondary)
        user_label.pack(side="left", padx=10)
        
        self.timer_label = tk.Label(row1, text=f"⏱️ Tiempo: 40s",
                                   font=("Arial", 12, "bold"), fg=self.color_accent, 
                                   bg=self.color_secondary)
        self.timer_label.pack(side="right", padx=10)
        
        row2 = tk.Frame(info_container, bg=self.color_secondary)
        row2.pack(fill="x", pady=5)
        
        matches_label = tk.Label(row2, text=f"🎯 Parejas: {self.matches_found}/6",
                                font=("Arial", 12, "bold"), fg=self.color_success, 
                                bg=self.color_secondary)
        matches_label.pack()
        
        game_container = tk.Frame(main_frame, bg=self.color_bg)
        game_container.pack(expand=True, padx=20, pady=20)
        
        game_frame = tk.Frame(game_container, bg=self.color_bg)
        game_frame.pack()
        
        # Grid 3x4 de botones (12 tarjetas = 6 pares)
        self.buttons = []
        for i in range(3):
            row = []
            for j in range(4):
                btn = tk.Button(game_frame, text="?", font=("Arial", 24, "bold"),
                              width=5, height=2, bg=self.color_secondary, 
                              fg=self.color_primary,
                              activebackground=self.color_accent, 
                              activeforeground=self.color_bg,
                              relief="raised", bd=2, cursor="hand2",
                              highlightbackground=self.color_primary,
                              highlightthickness=1,
                              command=lambda idx=i*4+j: self.click_card(idx))
                btn.grid(row=i, column=j, padx=4, pady=4, sticky="nsew")
                row.append(btn)
            self.buttons.append(row)
        
        bottom_frame = tk.Frame(main_frame, bg=self.color_bg)
        bottom_frame.pack(fill="x", padx=20, pady=20)
        
        btn_restart = tk.Button(bottom_frame, text="🔄 Reiniciar",
                               command=self.restart_game,
                               font=("Arial", 11, "bold"), bg=self.color_accent, 
                               fg="white",
                               padx=20, pady=10, cursor="hand2", relief="flat", bd=0,
                               activebackground=self.color_primary,
                               activeforeground=self.color_bg)
        btn_restart.pack(side="left", padx=10)
        
        btn_exit = tk.Button(bottom_frame, text="❌ Salir",
                            command=self.exit_game,
                            font=("Arial", 11, "bold"), bg=self.color_danger, 
                            fg="white",
                            padx=20, pady=10, cursor="hand2", relief="flat", bd=0,
                            activebackground=self.color_primary,
                            activeforeground=self.color_bg)
        btn_exit.pack(side="right", padx=10)
        
        bottom_deco = tk.Frame(main_frame, bg=self.color_accent, height=3)
        bottom_deco.pack(fill="x", side="bottom")
        
        self.update_timer()
    
    def click_card(self, index):
        """Maneja el clic en una tarjeta"""
        if not self.game_active or self.comparing or self.revealed[index]:
            return
        
        self.revealed[index] = True
        row = index // 4
        col = index % 4
        self.buttons[row][col].config(text=self.cards[index], bg=self.color_accent, 
                                      fg=self.color_bg, state="disabled", 
                                      disabledforeground=self.color_bg, relief="sunken")
        
        if self.first_click is None:
            self.first_click = index
        elif self.second_click is None:
            self.second_click = index
            self.comparing = True
            self.root.after(700, self.check_match)
    
    def check_match(self):
        """Verifica si las dos tarjetas seleccionadas coinciden"""
        if not self.game_active:
            return
            
        row1, col1 = self.first_click // 4, self.first_click % 4
        row2, col2 = self.second_click // 4, self.second_click % 4
        
        if self.cards[self.first_click] == self.cards[self.second_click]:
            self.matches_found += 1
            self.buttons[row1][col1].config(bg=self.color_success, 
                                           fg=self.color_bg, relief="flat")
            self.buttons[row2][col2].config(bg=self.color_success, 
                                           fg=self.color_bg, relief="flat")
            
            if self.matches_found == self.total_matches:
                self.win_game()
        else:
            self.revealed[self.first_click] = False
            self.revealed[self.second_click] = False
            self.buttons[row1][col1].config(text="?", bg=self.color_secondary, 
                                           fg=self.color_primary, state="normal", 
                                           relief="raised")
            self.buttons[row2][col2].config(text="?", bg=self.color_secondary, 
                                           fg=self.color_primary, state="normal", 
                                           relief="raised")
        
        self.first_click = None
        self.second_click = None
        self.comparing = False
    
    def update_timer(self):
        """Actualiza el temporizador cada segundo"""
        if self.game_active:
            self.time_left -= 1
            self.timer_label.config(text=f"⏱️ Tiempo: {self.time_left}s")
            
            if self.time_left <= 5:
                self.timer_label.config(fg=self.color_danger)
            
            if self.time_left <= 0:
                self.lose_game()
            else:
                self.timer_id = self.root.after(1000, self.update_timer)

    # --- NUEVA FUNCIÓN: Guardar el puntaje ---
    def guardar_puntaje(self):
        """Guarda el tiempo obtenido en el archivo"""
        try:
            with open(ARCHIVO_PUNTAJES, "a", encoding="utf-8") as f:
                # Formato: Nombre, Tiempo (segundos)
                f.write(f"{self.username},{self.elapsed_time}\n")
        except Exception as e:
            print(f"Error al guardar puntaje: {e}")

    # --- NUEVA FUNCIÓN: Ver el historial ---
    def ver_historial(self):
        """Muestra una ventana con los mejores tiempos"""
        ventana_historial = tk.Toplevel(self.root)
        ventana_historial.title("🏆 Récords - Memory Match")
        ventana_historial.geometry("350x450")
        ventana_historial.configure(bg=self.color_secondary)
        ventana_historial.transient(self.root)

        tk.Label(ventana_historial, text="MEJORES TIEMPOS", 
                font=("Arial", 16, "bold"), fg="gold", bg=self.color_secondary).pack(pady=15)

        texto_historial = tk.Text(ventana_historial, font=("Consolas", 12), 
                                 bg=self.color_bg, fg=self.color_primary, 
                                 height=15, width=35, relief="flat")
        texto_historial.pack(padx=15, pady=5)

        lista_puntajes = []
        if os.path.exists(ARCHIVO_PUNTAJES):
            try:
                with open(ARCHIVO_PUNTAJES, "r", encoding="utf-8") as f:
                    for linea in f:
                        if "," in linea:
                            nombre, tiempo = linea.strip().split(",")
                            # Guardamos nombre y tiempo (convertido a entero)
                            lista_puntajes.append((nombre, int(tiempo)))
            except:
                pass

        # Ordenar de MENOR a MAYOR (porque menos tiempo es mejor)
        lista_puntajes.sort(key=lambda x: x[1])

        # Mostrar top 10
        texto_historial.insert(tk.END, f"{'JUGADOR':<18} {'TIEMPO':<10}\n")
        texto_historial.insert(tk.END, "─"*30 + "\n")
        
        for i, (nom, tiempo) in enumerate(lista_puntajes[:10]):
            texto_historial.insert(tk.END, f"{i+1}. {nom:<15} {tiempo}s\n")

        texto_historial.config(state=tk.DISABLED)

        tk.Button(ventana_historial, text="Cerrar", command=ventana_historial.destroy,
                 bg=self.color_danger, fg="white", font=("Arial", 10, "bold"),
                 bd=0, padx=10, pady=5).pack(pady=15)

    def win_game(self):
        """Muestra pantalla de victoria"""
        self.game_active = False
        if self.timer_id:
            self.root.after_cancel(self.timer_id)
        
        self.elapsed_time = 40 - self.time_left
        
        # Guardar puntaje al ganar
        self.guardar_puntaje()

        messagebox.showinfo(f"🎉 ¡VICTORIA {self.username.upper()}! 🏆", 
                           f"¡Felicidades! 🎊\n\n"
                           f"✅ Completaste todas las parejas\n"
                           f"⏱️ Tiempo: {self.elapsed_time} segundos\n"
                           f"👤 Jugador: {self.username}")
        self.show_end_menu()
    
    def lose_game(self):
        """Muestra pantalla de derrota"""
        self.game_active = False
        if self.timer_id:
            self.root.after_cancel(self.timer_id)
        messagebox.showinfo(f"😢 DERROTA - {self.username.upper()}", 
                           f"Se acabó el tiempo 🕐\n\n"
                           f"❌ Lograste encontrar {self.matches_found} parejas de {self.total_matches}\n"
                           f"💪 ¡Inténtalo de nuevo {self.username}!")
        self.show_end_menu()
    
    def show_end_menu(self):
        """Muestra menú de fin del juego"""
        self.clear_window()
        
        main_frame = tk.Frame(self.root, bg=self.color_bg)
        main_frame.pack(expand=True, fill="both")
        
        top_deco = tk.Frame(main_frame, bg=self.color_primary, height=5)
        top_deco.pack(fill="x")
        
        frame = tk.Frame(main_frame, bg=self.color_bg)
        frame.pack(expand=True, pady=30)
        
        title = tk.Label(frame, text="¿Qué deseas hacer?", font=("Arial", 32, "bold"),
                        fg=self.color_primary, bg=self.color_bg)
        title.pack(pady=20)
        
        subtitle = tk.Label(frame, text=f"Puntuación: {self.matches_found}/6 parejas",
                           font=("Arial", 12), fg="#a0a0a0", bg=self.color_bg)
        subtitle.pack(pady=5)
        
        tk.Label(frame, text="", bg=self.color_bg).pack(pady=10)
        
        # Botón Reanudar
        btn_restart = self.create_rounded_button(frame, "🔄 REANUDAR JUEGO",
                                                self.restart_game,
                                                self.color_success, 
                                                "white")
        btn_restart.pack(pady=10)
        
        # Botón Ver Récords (NUEVO)
        btn_records = self.create_rounded_button(frame, "🏆 VER RÉCORDS",
                                                self.ver_historial,
                                                "#f1c40f", # Color amarillo/dorado
                                                "black")
        btn_records.pack(pady=10)

        # Botón Salir
        btn_exit = self.create_rounded_button(frame, "❌ SALIR DEL PROGRAMA",
                                             self.exit_program,
                                             self.color_danger, 
                                             "white")
        btn_exit.pack(pady=10)
        
        bottom_deco = tk.Frame(main_frame, bg=self.color_accent, height=5)
        bottom_deco.pack(fill="x", side="bottom")
    
    def restart_game(self):
        """Reinicia el juego"""
        self.initialize_game()
        self.show_game()
    
    def exit_game(self):
        """Sale del juego"""
        if messagebox.askyesno("Confirmación", "¿Deseas salir del juego?"):
            self.game_active = False
            if self.timer_id:
                self.root.after_cancel(self.timer_id)
            self.show_login()
    
    def exit_program(self):
        """Cierra el programa correctamente"""
        self.game_active = False
        if self.timer_id:
            self.root.after_cancel(self.timer_id)
        self.root.destroy()
    
    def clear_window(self):
        """Limpia todos los widgets de la ventana"""
        for widget in self.root.winfo_children():
            widget.destroy()

# ⭐ FUNCIÓN PARA LLAMAR DESDE EL MENÚ ⭐
def iniciar_juego():
    """Función para iniciar el juego desde el menú principal"""
    root = tk.Tk()
    app = MemoryMatchGame(root)
    root.mainloop()

if __name__ == "__main__":
    iniciar_juego()