import tkinter as tk
from tkinter import messagebox, simpledialog
import random
import time
import json
import os
from datetime import datetime

# ⭐ FUNCIÓN PARA LLAMAR DESDE EL MENÚ ⭐
def iniciar_juego():
    """Función para iniciar el juego desde el menú principal"""
    root = tk.Tk()
    juego = LaberintoJuego(root)
    root.mainloop()

# --- Configuración del juego ---
CELL_SIZE = 30
ROWS = 20
COLS = 25
TIME_LIMIT = 45

class GeneradorLaberinto:
    """Genera laberintos aleatorios complejos"""
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.maze = [['#' for _ in range(width)] for _ in range(height)]
    
    def generar(self):
        """Usa algoritmo de Prim para generar laberinto"""
        def carve_path(x, y):
            self.maze[y][x] = '0'
            direcciones = [(0, -2), (2, 0), (0, 2), (-2, 0)]
            random.shuffle(direcciones)
            
            for dx, dy in direcciones:
                nx, ny = x + dx, y + dy
                if 0 <= nx < self.width and 0 <= ny < self.height and self.maze[ny][nx] == '#':
                    self.maze[y + dy // 2][x + dx // 2] = '0'
                    carve_path(nx, ny)
        
        carve_path(1, 1)
        self.maze[1][1] = '0'
        
        # Encontrar salida lejana
        while True:
            exit_x = random.randint(self.width // 2, self.width - 3)
            exit_y = random.randint(self.height // 2, self.height - 3)
            if self.maze[exit_y][exit_x] == '0':
                break
        
        return self.maze, (1, 1), (exit_x, exit_y)

class LaberintoJuego:
    def __init__(self, root):
        self.root = root
        self.root.title("🌀 Laberinto Desafío - Contra Reloj")
        self.root.resizable(False, False)
        
        # Colores del tema
        self.color_fondo = "#1a1a2e"
        self.color_panel = "#16213e"
        self.color_texto = "#eaeaea"
        
        # Archivo para guardar historial
        self.archivo_historial = "historial_laberinto.json"
        
        # Obtener nombre del usuario
        self.nombre_usuario = simpledialog.askstring("Bienvenida", "¿Cuál es tu nombre de usuario?")
        if not self.nombre_usuario:
            self.nombre_usuario = "Jugador"
        
        # Variables del juego
        self.victorias = 0
        self.derrotas = 0
        self.tiempo_inicio = None
        self.tiempo_restante = TIME_LIMIT
        self.juego_activo = False
        self.laberinto = None
        self.salida = None
        self.inicio = None
        self.sesion_iniciada = time.time()
        
        # Frame superior para información
        frame_info = tk.Frame(root, bg="lightblue", height=80)
        frame_info.pack(fill=tk.X, padx=10, pady=10)
        
        info_text = f"Jugador: {self.nombre_usuario} | Victorias: {self.victorias} | Derrotas: {self.derrotas} | Tiempo límite: {TIME_LIMIT}s"
        self.label_info = tk.Label(frame_info, text=info_text, font=("Arial", 12, "bold"), bg="lightblue")
        self.label_info.pack()
        
        self.label_tiempo = tk.Label(frame_info, text=f"Tiempo restante: {TIME_LIMIT}s", 
                                      font=("Arial", 14, "bold"), fg="red", bg="lightblue")
        self.label_tiempo.pack()
        
        self.label_instrucciones = tk.Label(frame_info, 
                                             text="⬆ ⬇ ⬅ ➡ para moverte | Verde=Inicio | Oro=Salida | Azul=Tú",
                                             font=("Arial", 10), bg="lightblue")
        self.label_instrucciones.pack()
        
        # Frame para botones
        frame_botones = tk.Frame(root, bg="lightgray")
        frame_botones.pack(fill=tk.X, padx=10, pady=5)
        
        boton_historial = tk.Button(
            frame_botones,
            text="📊 Ver Historial",
            font=("Arial", 11, "bold"),
            bg="#3498db",
            fg="white",
            command=self.mostrar_historial,
            padx=15,
            pady=8,
            cursor="hand2"
        )
        boton_historial.pack(side=tk.LEFT, padx=5)
        
        boton_nueva_sesion = tk.Button(
            frame_botones,
            text="🆕 Nueva Sesión",
            font=("Arial", 11, "bold"),
            bg="#2ecc71",
            fg="white",
            command=self.nueva_sesion,
            padx=15,
            pady=8,
            cursor="hand2"
        )
        boton_nueva_sesion.pack(side=tk.LEFT, padx=5)
        
        # Canvas para el laberinto
        self.canvas = tk.Canvas(root, width=COLS*CELL_SIZE, height=ROWS*CELL_SIZE, 
                                bg="white", highlightthickness=2)
        self.canvas.pack(padx=10, pady=10)
        
        # Variables del jugador
        self.personaje = None
        self.player_pos = None
        
        # Eventos de teclado
        self.root.bind("<Up>", self.move_up)
        self.root.bind("<Down>", self.move_down)
        self.root.bind("<Left>", self.move_left)
        self.root.bind("<Right>", self.move_right)
        self.root.protocol("WM_DELETE_WINDOW", self.cerrar_juego)
        
        # Iniciar primer laberinto
        self.nueva_partida()
    
    def generar_laberinto(self):
        """Genera un nuevo laberinto aleatorio"""
        gen = GeneradorLaberinto(COLS, ROWS)
        maze, inicio, salida = gen.generar()
        
        # Convertir a formato de números
        maze_num = [[1 if cell == '#' else 0 for cell in row] for row in maze]
        return maze_num, inicio, salida
    
    def nueva_partida(self):
        """Inicia una nueva partida"""
        self.laberinto, self.inicio, self.salida = self.generar_laberinto()
        self.player_pos = list(self.inicio)
        self.tiempo_inicio = time.time()
        self.tiempo_restante = TIME_LIMIT
        self.juego_activo = True
        
        self.dibujar_laberinto()
        self.dibujar_jugador()
        self.actualizar_tiempo()
    
    def dibujar_laberinto(self):
        """Dibuja el laberinto en el canvas"""
        self.canvas.delete("all")
        
        for y in range(ROWS):
            for x in range(COLS):
                x1, y1 = x * CELL_SIZE, y * CELL_SIZE
                x2, y2 = x1 + CELL_SIZE, y1 + CELL_SIZE
                
                if self.laberinto[y][x] == 1:
                    self.canvas.create_rectangle(x1, y1, x2, y2, fill="black", outline="black")
                else:
                    self.canvas.create_rectangle(x1, y1, x2, y2, fill="white", outline="lightgray")
        
        # Marcar inicio
        ix, iy = self.inicio
        self.canvas.create_rectangle(ix*CELL_SIZE, iy*CELL_SIZE,
                                     ix*CELL_SIZE+CELL_SIZE, iy*CELL_SIZE+CELL_SIZE,
                                     fill="lightgreen", outline="green", width=2)
        
        # Marcar salida
        ex, ey = self.salida
        self.canvas.create_rectangle(ex*CELL_SIZE, ey*CELL_SIZE,
                                     ex*CELL_SIZE+CELL_SIZE, ey*CELL_SIZE+CELL_SIZE,
                                     fill="gold", outline="orange", width=2)
    
    def dibujar_jugador(self):
        """Dibuja el jugador en el canvas"""
        x, y = self.player_pos
        x1, y1 = x * CELL_SIZE + 5, y * CELL_SIZE + 5
        x2, y2 = x1 + CELL_SIZE - 10, y1 + CELL_SIZE - 10
        
        if self.personaje:
            self.canvas.delete(self.personaje)
        
        self.personaje = self.canvas.create_oval(x1, y1, x2, y2, fill="blue", outline="darkblue", width=2)
    
    def mover(self, dx, dy):
        """Mueve el jugador si es posible"""
        if not self.juego_activo:
            return
        
        new_x = self.player_pos[0] + dx
        new_y = self.player_pos[1] + dy
        
        # Validar límites y muros
        if new_y < 0 or new_y >= ROWS or new_x < 0 or new_x >= COLS:
            return
        if self.laberinto[new_y][new_x] == 1:
            return
        
        self.player_pos = [new_x, new_y]
        self.dibujar_jugador()
        
        # Comprobar si llegó a la salida
        if (new_x, new_y) == self.salida:
            self.victoria()
    
    def actualizar_tiempo(self):
        """Actualiza el contador de tiempo"""
        if not self.juego_activo:
            return
        
        tiempo_transcurrido = time.time() - self.tiempo_inicio
        self.tiempo_restante = TIME_LIMIT - tiempo_transcurrido
        
        if self.tiempo_restante <= 0:
            self.tiempo_restante = 0
            self.derrota()
            return
        
        color = "red" if self.tiempo_restante < 10 else "orange" if self.tiempo_restante < 20 else "green"
        self.label_tiempo.config(text=f"Tiempo restante: {self.tiempo_restante:.1f}s", fg=color)
        self.root.after(100, self.actualizar_tiempo)
    
    def victoria(self):
        """Maneja la victoria del jugador"""
        self.juego_activo = False
        self.victorias += 1
        tiempo_usado = TIME_LIMIT - self.tiempo_restante
        
        self.actualizar_info()
        self.mostrar_opciones_fin_partida(True, tiempo_usado)
    
    def derrota(self):
        """Maneja la derrota del jugador"""
        self.juego_activo = False
        self.derrotas += 1
        
        self.actualizar_info()
        self.mostrar_opciones_fin_partida(False, TIME_LIMIT)
    
    def actualizar_info(self):
        """Actualiza la información en pantalla"""
        info_text = f"Jugador: {self.nombre_usuario} | Victorias: {self.victorias} | Derrotas: {self.derrotas} | Tiempo límite: {TIME_LIMIT}s"
        self.label_info.config(text=info_text)
    
    def mostrar_opciones_fin_partida(self, victoria, tiempo):
        """Muestra ventana con opciones al terminar una partida"""
        ventana_opciones = tk.Toplevel(self.root)
        ventana_opciones.title("🎮 Fin de Partida")
        ventana_opciones.configure(bg=self.color_fondo)
        ventana_opciones.geometry("450x400")
        ventana_opciones.resizable(False, False)
        
        # Centrar ventana
        ventana_opciones.transient(self.root)
        ventana_opciones.grab_set()
        
        # Título
        if victoria:
            titulo_text = "🎉 ¡VICTORIA! 🎉"
            mensaje = f"¡Felicidades!\n\nCompletaste el laberinto en {tiempo:.1f} segundos"
        else:
            titulo_text = "⏰ ¡TIEMPO AGOTADO! ⏰"
            mensaje = "Se acabó el tiempo\n\n¡Intenta ser más rápido!"
        
        titulo = tk.Label(
            ventana_opciones,
            text=titulo_text,
            font=("Arial Black", 18, "bold"),
            bg=self.color_fondo,
            fg=self.color_texto
        )
        titulo.pack(pady=20)
        
        # Mensaje del resultado
        label_mensaje = tk.Label(
            ventana_opciones,
            text=mensaje,
            font=("Arial", 13),
            bg=self.color_fondo,
            fg=self.color_texto,
            justify=tk.CENTER
        )
        label_mensaje.pack(pady=15)
        
        # Estadísticas de la sesión
        frame_stats = tk.Frame(ventana_opciones, bg=self.color_panel, relief=tk.RAISED, bd=3)
        frame_stats.pack(pady=15, padx=30, fill=tk.X)
        
        label_stats = tk.Label(
            frame_stats,
            text=f"📊 ESTADÍSTICAS DE LA SESIÓN\n\n✅ Victorias: {self.victorias}\n❌ Derrotas: {self.derrotas}",
            font=("Arial", 12, "bold"),
            bg=self.color_panel,
            fg="#ffd700"
        )
        label_stats.pack(pady=15)
        
        # Frame de botones
        frame_botones = tk.Frame(ventana_opciones, bg=self.color_fondo)
        frame_botones.pack(pady=20)
        
        # Botón Reanudar
        boton_reanudar = tk.Button(
            frame_botones,
            text="▶️ Siguiente Laberinto",
            font=("Arial", 12, "bold"),
            bg="#2ecc71",
            fg="white",
            command=lambda: self.reanudar_partida(ventana_opciones),
            padx=20,
            pady=12,
            relief=tk.RAISED,
            bd=3,
            cursor="hand2"
        )
        boton_reanudar.pack(pady=5)
        
        # Botón Ver Historial
        boton_ver_historial = tk.Button(
            frame_botones,
            text="📊 Ver Historial",
            font=("Arial", 12, "bold"),
            bg="#3498db",
            fg="white",
            command=lambda: self.ver_historial_desde_opciones(ventana_opciones),
            padx=25,
            pady=12,
            relief=tk.RAISED,
            bd=3,
            cursor="hand2"
        )
        boton_ver_historial.pack(pady=5)
        
        # Botón Finalizar Sesión
        boton_finalizar = tk.Button(
            frame_botones,
            text="💾 Finalizar Sesión",
            font=("Arial", 11, "bold"),
            bg="#e74c3c",
            fg="white",
            command=lambda: self.finalizar_desde_opciones(ventana_opciones),
            padx=25,
            pady=10,
            relief=tk.RAISED,
            bd=3,
            cursor="hand2"
        )
        boton_finalizar.pack(pady=5)
    
    def reanudar_partida(self, ventana):
        """Cierra la ventana de opciones y crea un nuevo laberinto"""
        ventana.destroy()
        self.nueva_partida()
    
    def ver_historial_desde_opciones(self, ventana_opciones):
        """Abre el historial manteniendo la ventana de opciones"""
        self.mostrar_historial()
    
    def finalizar_desde_opciones(self, ventana):
        """Finaliza la sesión y guarda en historial"""
        ventana.destroy()
        self.nueva_sesion()
    
    def nueva_sesion(self):
        """Guarda la sesión actual y reinicia estadísticas"""
        if self.victorias > 0 or self.derrotas > 0:
            self.guardar_historial()
        
        self.victorias = 0
        self.derrotas = 0
        self.sesion_iniciada = time.time()
        self.actualizar_info()
        self.nueva_partida()
        messagebox.showinfo("Nueva Sesión", "¡Sesión anterior guardada!\n\nComienza una nueva sesión.")
    
    def guardar_historial(self):
        """Guarda la sesión en el historial JSON"""
        # Leer historial existente
        historial = []
        if os.path.exists(self.archivo_historial):
            try:
                with open(self.archivo_historial, 'r', encoding='utf-8') as f:
                    historial = json.load(f)
            except:
                historial = []
        
        # Calcular duración de la sesión
        duracion_sesion = time.time() - self.sesion_iniciada
        minutos = int(duracion_sesion // 60)
        segundos = int(duracion_sesion % 60)
        
        # Calcular porcentaje de victorias
        total_partidas = self.victorias + self.derrotas
        porcentaje = (self.victorias / total_partidas * 100) if total_partidas > 0 else 0
        
        # Crear nuevo registro
        registro = {
            "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "jugador": self.nombre_usuario,
            "victorias": self.victorias,
            "derrotas": self.derrotas,
            "total_partidas": total_partidas,
            "porcentaje_victoria": round(porcentaje, 1),
            "duracion": f"{minutos}m {segundos}s"
        }
        
        # Agregar al historial
        historial.append(registro)
        
        # Guardar en archivo
        try:
            with open(self.archivo_historial, 'w', encoding='utf-8') as f:
                json.dump(historial, f, indent=4, ensure_ascii=False)
            print("✅ Historial guardado correctamente")
        except Exception as e:
            print(f"❌ Error al guardar historial: {e}")
    
    def mostrar_historial(self):
        """Muestra el historial de sesiones en una ventana nueva"""
        ventana_historial = tk.Toplevel(self.root)
        ventana_historial.title("📊 Historial de Sesiones")
        ventana_historial.configure(bg=self.color_fondo)
        ventana_historial.geometry("750x550")
        
        # Título
        titulo = tk.Label(
            ventana_historial,
            text="📊 HISTORIAL DE SESIONES 📊",
            font=("Arial Black", 16, "bold"),
            bg=self.color_fondo,
            fg=self.color_texto
        )
        titulo.pack(pady=10)
        
        # Frame con scrollbar
        frame_scroll = tk.Frame(ventana_historial, bg=self.color_fondo)
        frame_scroll.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        scrollbar = tk.Scrollbar(frame_scroll)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Text widget para mostrar historial
        text_historial = tk.Text(
            frame_scroll,
            font=("Courier", 10),
            bg=self.color_panel,
            fg=self.color_texto,
            yscrollcommand=scrollbar.set,
            wrap=tk.WORD,
            padx=10,
            pady=10
        )
        text_historial.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=text_historial.yview)
        
        # Leer y mostrar historial
        if os.path.exists(self.archivo_historial):
            try:
                with open(self.archivo_historial, 'r', encoding='utf-8') as f:
                    historial = json.load(f)
                
                if historial:
                    for i, sesion in enumerate(reversed(historial), 1):
                        texto = f"{'='*65}\n"
                        texto += f"SESIÓN #{len(historial) - i + 1}\n"
                        texto += f"{'='*65}\n"
                        texto += f"📅 Fecha: {sesion['fecha']}\n"
                        texto += f"👤 Jugador: {sesion['jugador']}\n"
                        texto += f"⏱️  Duración: {sesion['duracion']}\n"
                        texto += f"✅ Victorias: {sesion['victorias']} | ❌ Derrotas: {sesion['derrotas']}\n"
                        texto += f"🎮 Total de partidas: {sesion['total_partidas']}\n"
                        texto += f"📈 Porcentaje de victoria: {sesion['porcentaje_victoria']}%\n\n"
                        text_historial.insert(tk.END, texto)
                    
                    # Estadísticas generales
                    total_sesiones = len(historial)
                    total_victorias = sum(s['victorias'] for s in historial)
                    total_derrotas = sum(s['derrotas'] for s in historial)
                    total_partidas = sum(s['total_partidas'] for s in historial)
                    
                    text_historial.insert(tk.END, f"\n{'='*65}\n")
                    text_historial.insert(tk.END, f"📈 ESTADÍSTICAS GLOBALES\n")
                    text_historial.insert(tk.END, f"{'='*65}\n")
                    text_historial.insert(tk.END, f"Total de sesiones: {total_sesiones}\n")
                    text_historial.insert(tk.END, f"Total de partidas jugadas: {total_partidas}\n")
                    text_historial.insert(tk.END, f"Victorias totales: {total_victorias}\n")
                    text_historial.insert(tk.END, f"Derrotas totales: {total_derrotas}\n")
                    if total_partidas > 0:
                        porcentaje_global = (total_victorias / total_partidas * 100)
                        text_historial.insert(tk.END, f"Porcentaje global de victoria: {porcentaje_global:.1f}%\n")
                    text_historial.insert(tk.END, f"{'='*65}\n")
                else:
                    text_historial.insert(tk.END, "📭 No hay sesiones guardadas aún.\n\n")
                    text_historial.insert(tk.END, "💡 Juega algunas partidas y presiona 'Nueva Sesión'\n")
                    text_historial.insert(tk.END, "   para guardar los resultados en el historial.")
            except Exception as e:
                text_historial.insert(tk.END, f"❌ Error al leer historial: {e}\n")
        else:
            text_historial.insert(tk.END, "📭 No hay sesiones guardadas aún.\n\n")
            text_historial.insert(tk.END, "💡 Juega algunas partidas y presiona 'Nueva Sesión'\n")
            text_historial.insert(tk.END, "   para guardar los resultados en el historial.")
        
        text_historial.config(state=tk.DISABLED)
        
        # Frame de botones
        frame_botones_historial = tk.Frame(ventana_historial, bg=self.color_fondo)
        frame_botones_historial.pack(pady=10)
        
        # Botón para limpiar historial
        boton_limpiar = tk.Button(
            frame_botones_historial,
            text="🗑️ Limpiar Historial",
            font=("Arial", 11, "bold"),
            bg="#e74c3c",
            fg="white",
            command=lambda: self.limpiar_historial(ventana_historial),
            padx=15,
            pady=8
        )
        boton_limpiar.pack(side=tk.LEFT, padx=5)
        
        # Botón para cerrar
        boton_cerrar = tk.Button(
            frame_botones_historial,
            text="Cerrar",
            font=("Arial", 11, "bold"),
            bg="#95a5a6",
            fg="white",
            command=ventana_historial.destroy,
            padx=20,
            pady=8
        )
        boton_cerrar.pack(side=tk.LEFT, padx=5)
    
    def limpiar_historial(self, ventana):
        """Limpia todo el historial de sesiones"""
        respuesta = messagebox.askyesno(
            "Confirmar",
            "¿Estás seguro de que quieres eliminar todo el historial?\n\nEsta acción no se puede deshacer.",
            parent=ventana
        )
        
        if respuesta:
            try:
                if os.path.exists(self.archivo_historial):
                    os.remove(self.archivo_historial)
                messagebox.showinfo("Éxito", "Historial eliminado correctamente.", parent=ventana)
                ventana.destroy()
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo eliminar el historial:\n{e}", parent=ventana)
    
    def move_up(self, event):
        self.mover(0, -1)
    
    def move_down(self, event):
        self.mover(0, 1)
    
    def move_left(self, event):
        self.mover(-1, 0)
    
    def move_right(self, event):
        self.mover(1, 0)
    
    def cerrar_juego(self):
        """Cierra el juego de forma segura"""
        if self.victorias > 0 or self.derrotas > 0:
            resultado = messagebox.askyesnocancel(
                "Salir", 
                f"¿Deseas guardar la sesión actual?\n\nVictorias: {self.victorias} | Derrotas: {self.derrotas}\n\n• Sí: Guardar y salir\n• No: Salir sin guardar\n• Cancelar: Continuar jugando"
            )
            
            if resultado is None:  # Cancelar
                return
            elif resultado:  # Sí - Guardar
                self.guardar_historial()
        
        self.root.destroy()

# --- Ejecutar el juego ---
if __name__ == "__main__":
    try:
        root = tk.Tk()
        juego = LaberintoJuego(root)
        root.mainloop()
    except Exception as e:
        print(f"Error: {e}")
    finally:
        print("Programa finalizado correctamente.")