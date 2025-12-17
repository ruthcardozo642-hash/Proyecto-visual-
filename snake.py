import tkinter as tk
from tkinter import messagebox
import random
import os  # Necesario para verificar si existe el archivo de texto

# --- CONFIGURACIÓN DEL JUEGO ---
ANCHO = 600
ALTO = 400
TAM_CUADRO = 20
VELOCIDAD_INICIAL = 150  # milisegundos (menos = más rápido)
ARCHIVO_PUNTAJES = "puntajes.txt" # Nombre del archivo donde se guardarán los datos

# --- CLASE SNAKE ---
class Snake:
    def __init__(self, canvas):
        self.canvas = canvas
        self.cuerpo = [(100, 100), (80, 100), (60, 100)]
        self.direccion = "Right"
        self.siguiente_direccion = "Right"
        self.cuadros = []
        self.crear_serpiente()

    def crear_serpiente(self):
        for x, y in self.cuerpo:
            cuadro = self.canvas.create_rectangle(x, y, x + TAM_CUADRO, y + TAM_CUADRO, fill="green", outline="black")
            self.cuadros.append(cuadro)

    def mover(self):
        # Usar la siguiente dirección si es válida
        opuestos = {"Up": "Down", "Down": "Up", "Left": "Right", "Right": "Left"}
        if self.siguiente_direccion != opuestos.get(self.direccion):
            self.direccion = self.siguiente_direccion
        
        cabeza_x, cabeza_y = self.cuerpo[0]

        if self.direccion == "Up":
            cabeza_y -= TAM_CUADRO
        elif self.direccion == "Down":
            cabeza_y += TAM_CUADRO
        elif self.direccion == "Left":
            cabeza_x -= TAM_CUADRO
        elif self.direccion == "Right":
            cabeza_x += TAM_CUADRO

        nueva_cabeza = (cabeza_x, cabeza_y)
        self.cuerpo = [nueva_cabeza] + self.cuerpo[:-1]

        for i, cuadro in enumerate(self.cuadros):
            x, y = self.cuerpo[i]
            self.canvas.coords(cuadro, x, y, x + TAM_CUADRO, y + TAM_CUADRO)

    def crecer(self):
        cola_x, cola_y = self.cuerpo[-1]
        self.cuerpo.append((cola_x, cola_y))
        cuadro = self.canvas.create_rectangle(cola_x, cola_y, cola_x + TAM_CUADRO, cola_y + TAM_CUADRO, fill="green", outline="black")
        self.cuadros.append(cuadro)

    def choca_con_borde(self):
        x, y = self.cuerpo[0]
        return x < 0 or x >= ANCHO or y < 0 or y >= ALTO

    def choca_con_cuerpo(self):
        return self.cuerpo[0] in self.cuerpo[1:]

    def limpiar(self):
        """Elimina la serpiente del canvas"""
        try:
            for cuadro in self.cuadros:
                self.canvas.delete(cuadro)
            self.cuadros = []
            self.cuerpo = [(100, 100), (80, 100), (60, 100)]
            self.direccion = "Right"
            self.siguiente_direccion = "Right"
        except:
            pass

# --- CLASE COMIDA ---
class Comida:
    def __init__(self, canvas):
        self.canvas = canvas
        self.x = 0
        self.y = 0
        self.obj = None
        self.crear_comida()

    def crear_comida(self):
        self.x = random.randint(0, (ANCHO // TAM_CUADRO) - 1) * TAM_CUADRO
        self.y = random.randint(0, (ALTO // TAM_CUADRO) - 1) * TAM_CUADRO
        if self.obj:
            self.canvas.delete(self.obj)
        self.obj = self.canvas.create_oval(self.x, self.y, self.x + TAM_CUADRO, self.y + TAM_CUADRO, fill="red")

    def limpiar(self):
        """Elimina la comida del canvas"""
        try:
            if self.obj:
                self.canvas.delete(self.obj)
                self.obj = None
        except:
            pass

# --- CLASE JUEGO ---
class Juego:
    def __init__(self, root):
        self.root = root
        self.root.title("🐍 Snake Game con Tkinter")
        self.root.resizable(False, False)
        self.root.protocol("WM_DELETE_WINDOW", self.cerrar_ventana_segura)
        
        self.usuario = ""
        self.juego_iniciado = False
        self.id_juego = None
        self.ventana_abierta = True
        self.en_menu_fin = False
        
        # Crear pantalla de inicio
        self.crear_pantalla_inicio()

    def crear_pantalla_inicio(self):
        """Crea la pantalla inicial para pedir el nombre"""
        self.frame_inicio = tk.Frame(self.root, bg="#1a1a1a")
        self.frame_inicio.pack(fill=tk.BOTH, expand=True)

        titulo = tk.Label(self.frame_inicio, text="🐍 SNAKE GAME 🐍", 
                         font=("Consolas", 30, "bold"), bg="#1a1a1a", fg="lime")
        titulo.pack(pady=40)

        instrucciones = tk.Label(self.frame_inicio, 
                                text="Controles:\nJ = Izquierda | L = Derecha\nI = Arriba | K = Abajo",
                                font=("Consolas", 14), bg="#1a1a1a", fg="cyan")
        instrucciones.pack(pady=20)

        tk.Label(self.frame_inicio, text="Ingresa tu nombre:", 
                font=("Consolas", 14), bg="#1a1a1a", fg="white").pack(pady=10)
        
        self.entrada_nombre = tk.Entry(self.frame_inicio, font=("Consolas", 14), width=25)
        self.entrada_nombre.pack(pady=10)
        self.entrada_nombre.focus()
        self.entrada_nombre.bind("<Return>", lambda e: self.iniciar_juego())

        boton = tk.Button(self.frame_inicio, text="JUGAR", command=self.iniciar_juego,
                         font=("Consolas", 14, "bold"), bg="green", fg="white", 
                         padx=20, pady=10)
        boton.pack(pady=20)

    def iniciar_juego(self):
        """Inicia el juego después de obtener el nombre"""
        nombre = self.entrada_nombre.get().strip()
        if not nombre:
            messagebox.showwarning("Advertencia", "Por favor ingresa un nombre")
            return
        
        self.usuario = nombre
        self.juego_iniciado = True
        self.en_menu_fin = False
        
        try:
            self.frame_inicio.destroy()
        except:
            pass
        
        try:
            self.canvas.destroy()
        except:
            pass

        self.canvas = tk.Canvas(self.root, width=ANCHO, height=ALTO, bg="black")
        self.canvas.pack()

        self.puntaje = 0
        self.velocidad = VELOCIDAD_INICIAL
        self.serpiente = Snake(self.canvas)
        self.comida = Comida(self.canvas)
        self.jugando = True
        self.comidas_comidas = 0

        for widget in self.root.winfo_children():
            if isinstance(widget, tk.Label):
                try:
                    widget.destroy()
                except:
                    pass

        self.label_puntaje = tk.Label(self.root, text=f"Puntaje: {self.puntaje}", 
                                      font=("Consolas", 14), bg="black", fg="white")
        self.label_puntaje.pack()

        self.label_usuario = tk.Label(self.root, text=f"Jugador: {self.usuario}", 
                                      font=("Consolas", 12), bg="black", fg="cyan")
        self.label_usuario.pack()

        self.root.unbind("<j>")
        self.root.unbind("<J>")
        self.root.unbind("<l>")
        self.root.unbind("<L>")
        self.root.unbind("<i>")
        self.root.unbind("<I>")
        self.root.unbind("<k>")
        self.root.unbind("<K>")

        self.root.bind("<j>", lambda e: self.cambiar_direccion("Left"))
        self.root.bind("<J>", lambda e: self.cambiar_direccion("Left"))
        self.root.bind("<l>", lambda e: self.cambiar_direccion("Right"))
        self.root.bind("<L>", lambda e: self.cambiar_direccion("Right"))
        self.root.bind("<i>", lambda e: self.cambiar_direccion("Up"))
        self.root.bind("<I>", lambda e: self.cambiar_direccion("Up"))
        self.root.bind("<k>", lambda e: self.cambiar_direccion("Down"))
        self.root.bind("<K>", lambda e: self.cambiar_direccion("Down"))

        self.actualizar_juego()

    def cambiar_direccion(self, nueva):
        if self.jugando:
            self.serpiente.siguiente_direccion = nueva

    def actualizar_juego(self):
        if not self.jugando or not self.ventana_abierta:
            return

        self.serpiente.mover()

        if self.serpiente.choca_con_borde() or self.serpiente.choca_con_cuerpo():
            self.fin_del_juego()
            return

        cabeza_x, cabeza_y = self.serpiente.cuerpo[0]
        if cabeza_x == self.comida.x and cabeza_y == self.comida.y:
            self.serpiente.crecer()
            self.comida.crear_comida()
            self.comidas_comidas += 1
            self.puntaje += 10
            self.velocidad = max(50, self.velocidad - 2)
            self.label_puntaje.config(text=f"Puntaje: {self.puntaje}")

        self.id_juego = self.root.after(self.velocidad, self.actualizar_juego)

    def guardar_puntaje(self):
        """Guarda el puntaje actual en el archivo de texto"""
        try:
            with open(ARCHIVO_PUNTAJES, "a", encoding="utf-8") as f:
                f.write(f"{self.usuario},{self.puntaje}\n")
        except Exception as e:
            print(f"Error al guardar puntaje: {e}")

    def ver_historial(self):
        """Muestra una ventana con los mejores puntajes"""
        ventana_historial = tk.Toplevel(self.root)
        ventana_historial.title("🏆 Salón de la Fama")
        ventana_historial.geometry("300x400")
        ventana_historial.configure(bg="#222222")
        ventana_historial.transient(self.root)

        tk.Label(ventana_historial, text="MEJORES PUNTAJES", 
                font=("Consolas", 16, "bold"), fg="gold", bg="#222222").pack(pady=10)

        texto_historial = tk.Text(ventana_historial, font=("Consolas", 12), bg="#333333", fg="white", height=15, width=30)
        texto_historial.pack(padx=10, pady=5)

        lista_puntajes = []
        if os.path.exists(ARCHIVO_PUNTAJES):
            try:
                with open(ARCHIVO_PUNTAJES, "r", encoding="utf-8") as f:
                    for linea in f:
                        if "," in linea:
                            nombre, pts = linea.strip().split(",")
                            lista_puntajes.append((nombre, int(pts)))
            except:
                pass

        # Ordenar de mayor a menor puntaje
        lista_puntajes.sort(key=lambda x: x[1], reverse=True)

        # Mostrar top 10
        texto_historial.insert(tk.END, f"{'JUGADOR':<15} {'PUNTOS':<10}\n")
        texto_historial.insert(tk.END, "-"*25 + "\n")
        
        for i, (nom, pts) in enumerate(lista_puntajes[:10]):
            texto_historial.insert(tk.END, f"{i+1}. {nom:<12} {pts:<10}\n")

        texto_historial.config(state=tk.DISABLED) # Para que no se pueda escribir encima

        tk.Button(ventana_historial, text="Cerrar", command=ventana_historial.destroy,
                 bg="red", fg="white", font=("Consolas", 10)).pack(pady=10)


    def fin_del_juego(self):
        self.jugando = False
        
        # Guardar el puntaje automáticamente al perder
        self.guardar_puntaje()

        self.canvas.create_text(ANCHO / 2, ALTO / 2, text="GAME OVER", fill="red", 
                               font=("Consolas", 30), tags="game_over")
        self.canvas.create_text(ANCHO / 2, ALTO / 2 + 40, text=f"Puntaje final: {self.puntaje}", 
                               fill="white", font=("Consolas", 16), tags="game_over")
        self.canvas.create_text(ANCHO / 2, ALTO / 2 + 80, text=f"Jugador: {self.usuario}", 
                               fill="cyan", font=("Consolas", 12), tags="game_over")

        # Mostrar diálogo con opciones después de un pequeño delay
        self.root.after(800, self.mostrar_opciones_fin)

    def mostrar_opciones_fin(self):
        """Muestra opciones al terminar el juego"""
        if not self.ventana_abierta or self.en_menu_fin:
            return

        self.en_menu_fin = True
        self.jugando = False

        ventana_fin = tk.Toplevel(self.root)
        ventana_fin.title("Fin del Juego")
        ventana_fin.geometry("400x250") # Aumenté un poco el tamaño
        ventana_fin.transient(self.root)
        ventana_fin.grab_set()
        ventana_fin.resizable(False, False)
        ventana_fin.configure(bg="#222222")

        # Frame superior
        frame_info = tk.Frame(ventana_fin, bg="#222222")
        frame_info.pack(pady=10, fill=tk.BOTH, expand=True)

        tk.Label(frame_info, text="🎮 FIN DEL JUEGO 🎮", 
                font=("Consolas", 14, "bold"), fg="yellow", bg="#222222").pack(pady=2)
        tk.Label(frame_info, text=f"Puntaje Final: {self.puntaje}", 
                font=("Consolas", 13, "bold"), fg="lime", bg="#222222").pack(pady=2)
        tk.Label(frame_info, text=f"Partida Guardada ✓", 
                font=("Consolas", 10), fg="gray", bg="#222222").pack(pady=1)

        tk.Label(frame_info, text="¿Qué deseas hacer?", 
                font=("Consolas", 12, "bold"), fg="white", bg="#222222").pack(pady=5)

        frame_botones = tk.Frame(ventana_fin, bg="#222222")
        frame_botones.pack(pady=10)

        def reanudar():
            if not self.ventana_abierta:
                return
            try:
                ventana_fin.destroy()
            except:
                pass
            self.en_menu_fin = False
            self.iniciar_juego()

        def salir():
            try:
                ventana_fin.destroy()
            except:
                pass
            self.cerrar_ventana_segura()

        # Botón REANUDAR
        tk.Button(frame_botones, text="↺ REANUDAR", command=reanudar,
                 font=("Consolas", 10, "bold"), bg="green", fg="white", width=12,
                 activebackground="lime").grid(row=0, column=0, padx=5, pady=5)
        
        # Botón HISTORIAL (NUEVO)
        tk.Button(frame_botones, text="🏆 RÉCORDS", command=self.ver_historial,
                 font=("Consolas", 10, "bold"), bg="blue", fg="white", width=12,
                 activebackground="cyan").grid(row=0, column=1, padx=5, pady=5)
        
        # Botón SALIR
        tk.Button(frame_botones, text="✗ SALIR", command=salir,
                 font=("Consolas", 10, "bold"), bg="red", fg="white", width=12,
                 activebackground="orange").grid(row=1, column=0, columnspan=2, pady=5)

    def cerrar_ventana_segura(self):
        """Maneja el cierre seguro de la ventana"""
        if not self.ventana_abierta:
            return
        
        self.ventana_abierta = False
        
        try:
            if self.id_juego:
                self.root.after_cancel(self.id_juego)
        except:
            pass
        
        # Intentar cerrar root si aún existe
        try:
            self.root.destroy()
        except:
            pass
        # Salir de python
        try:
            self.root.quit()
        except:
            pass

# --- MAIN ---
if __name__ == "__main__":
    root = tk.Tk()
    root.geometry("600x600") # Un poco más alto para que quepan bien los widgets
    juego = Juego(root)
    root.mainloop()
    # ⭐ FUNCIÓN PARA LLAMAR DESDE EL MENÚ ⭐
def iniciar_juego():
    """Función para iniciar el juego desde el menú principal"""
    root = tk.Tk()
    root.geometry("600x550")
    juego = Juego(root)
    root.mainloop()

if __name__ == "__main__":
    main() 