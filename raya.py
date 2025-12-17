import tkinter as tk
from tkinter import messagebox, simpledialog
import json
import os
from datetime import datetime

class TresEnRaya:
    def __init__(self, root):
        self.root = root
        self.root.title("🎮 Tres en Raya - Edición Premium")
        self.root.configure(bg="#1a1a2e")
        
        # Colores del tema
        self.color_fondo = "#1a1a2e"
        self.color_panel = "#16213e"
        self.color_x = "#ff6b9d"
        self.color_o = "#4ecdc4"
        self.color_boton = "#2d3561"
        self.color_texto = "#eaeaea"
        
        # Variables del juego
        self.jugador_actual = "X"
        self.tablero = [""] * 9
        self.botones = []
        self.jugador1_nombre = ""
        self.jugador2_nombre = ""
        self.puntos_jugador1 = 0
        self.puntos_jugador2 = 0
        self.juego_activo = True
        self.partidas_jugadas = 0
        
        # Archivo para guardar historial
        self.archivo_historial = "historial_puntajes.json"
        
        self.pedir_nombres()
        self.crear_interfaz()

    def pedir_nombres(self):
        """Solicita los nombres de los jugadores"""
        self.jugador1_nombre = simpledialog.askstring(
            "Jugador 1", 
            "Nombre del Jugador 1 (X):",
            parent=self.root
        ) or "Jugador 1"
        
        self.jugador2_nombre = simpledialog.askstring(
            "Jugador 2", 
            "Nombre del Jugador 2 (O):",
            parent=self.root
        ) or "Jugador 2"

    def crear_interfaz(self):
        # Frame superior con información
        frame_info = tk.Frame(self.root, bg=self.color_fondo)
        frame_info.grid(row=0, column=0, columnspan=3, pady=10)
        
        # Título
        titulo = tk.Label(
            frame_info, 
            text="🎮 TRES EN RAYA 🎮",
            font=("Arial Black", 20, "bold"),
            bg=self.color_fondo,
            fg=self.color_texto
        )
        titulo.pack()
        
        # Frame de puntuación
        frame_puntos = tk.Frame(self.root, bg=self.color_panel, relief=tk.RAISED, bd=3)
        frame_puntos.grid(row=1, column=0, columnspan=3, pady=5, padx=20, sticky="ew")
        
        # Etiqueta Jugador 1
        self.label_jugador1 = tk.Label(
            frame_puntos,
            text=f"{self.jugador1_nombre} (X): {self.puntos_jugador1}",
            font=("Arial", 14, "bold"),
            bg=self.color_panel,
            fg=self.color_x,
            width=20
        )
        self.label_jugador1.grid(row=0, column=0, padx=10, pady=10)
        
        # Turno actual
        self.label_turno = tk.Label(
            frame_puntos,
            text="🎯 Turno: " + self.jugador1_nombre,
            font=("Arial", 12, "bold"),
            bg=self.color_panel,
            fg="#ffd700"
        )
        self.label_turno.grid(row=0, column=1, padx=10, pady=10)
        
        # Etiqueta Jugador 2
        self.label_jugador2 = tk.Label(
            frame_puntos,
            text=f"{self.jugador2_nombre} (O): {self.puntos_jugador2}",
            font=("Arial", 14, "bold"),
            bg=self.color_panel,
            fg=self.color_o,
            width=20
        )
        self.label_jugador2.grid(row=0, column=2, padx=10, pady=10)
        
        # Crear tablero de juego
        frame_tablero = tk.Frame(self.root, bg=self.color_fondo)
        frame_tablero.grid(row=2, column=0, columnspan=3, pady=10)
        
        for i in range(9):
            boton = tk.Button(
                frame_tablero,
                text="",
                font=("Arial", 40, "bold"),
                height=2,
                width=5,
                bg=self.color_boton,
                fg=self.color_texto,
                activebackground="#3d4574",
                relief=tk.RAISED,
                bd=5,
                cursor="hand2",
                command=lambda i=i: self.hacer_movimiento(i)
            )
            boton.grid(row=i // 3, column=i % 3, padx=5, pady=5)
            self.botones.append(boton)
        
        # Botones de control
        frame_botones = tk.Frame(self.root, bg=self.color_fondo)
        frame_botones.grid(row=3, column=0, columnspan=3, pady=15)
        
        boton_reiniciar = tk.Button(
            frame_botones,
            text="🔄 Reiniciar Juego",
            font=("Arial", 12, "bold"),
            bg="#e94560",
            fg="white",
            command=self.reiniciar_juego,
            padx=20,
            pady=10,
            relief=tk.RAISED,
            bd=3,
            cursor="hand2"
        )
        boton_reiniciar.pack(side=tk.LEFT, padx=5)
        
        boton_nueva_partida = tk.Button(
            frame_botones,
            text="🆕 Nueva Partida",
            font=("Arial", 12, "bold"),
            bg="#2ecc71",
            fg="white",
            command=self.nueva_partida,
            padx=20,
            pady=10,
            relief=tk.RAISED,
            bd=3,
            cursor="hand2"
        )
        boton_nueva_partida.pack(side=tk.LEFT, padx=5)
        
        boton_historial = tk.Button(
            frame_botones,
            text="📊 Ver Historial",
            font=("Arial", 12, "bold"),
            bg="#3498db",
            fg="white",
            command=self.mostrar_historial,
            padx=20,
            pady=10,
            relief=tk.RAISED,
            bd=3,
            cursor="hand2"
        )
        boton_historial.pack(side=tk.LEFT, padx=5)

    def hacer_movimiento(self, indice):
        if self.tablero[indice] == "" and self.juego_activo:
            # Guardar el símbolo en el tablero
            self.tablero[indice] = self.jugador_actual
            
            # Mostrar X u O en el botón
            self.botones[indice].config(
                text=self.jugador_actual,
                disabledforeground=self.color_x if self.jugador_actual == "X" else self.color_o,
                state="disabled"
            )
            
            # Colorear el texto según el jugador
            if self.jugador_actual == "X":
                self.botones[indice]["fg"] = self.color_x
            else:
                self.botones[indice]["fg"] = self.color_o
            
            # Verificar ganador
            if self.verificar_ganador():
                self.juego_activo = False
                ganador = self.jugador1_nombre if self.jugador_actual == "X" else self.jugador2_nombre
                
                # Actualizar puntos
                if self.jugador_actual == "X":
                    self.puntos_jugador1 += 1
                else:
                    self.puntos_jugador2 += 1
                
                self.partidas_jugadas += 1
                self.actualizar_marcador()
                self.resaltar_ganador()
                
                # Deshabilitar todos los botones
                for boton in self.botones:
                    boton.config(state="disabled")
                
                # Mostrar ventana de opciones después de la victoria
                self.mostrar_opciones_fin_ronda(f"¡Felicidades {ganador}!\n¡Has ganado esta ronda!")
                
            elif "" not in self.tablero:
                self.juego_activo = False
                self.partidas_jugadas += 1
                
                # Deshabilitar todos los botones
                for boton in self.botones:
                    boton.config(state="disabled")
                
                # Mostrar ventana de opciones después del empate
                self.mostrar_opciones_fin_ronda("¡Es un empate!\nAmbos jugadores son muy buenos.")
            else:
                # Cambiar turno
                self.jugador_actual = "O" if self.jugador_actual == "X" else "X"
                nombre_turno = self.jugador1_nombre if self.jugador_actual == "X" else self.jugador2_nombre
                self.label_turno["text"] = f"🎯 Turno: {nombre_turno}"

    def verificar_ganador(self):
        combinaciones_ganadoras = [
            (0, 1, 2), (3, 4, 5), (6, 7, 8),  # Filas
            (0, 3, 6), (1, 4, 7), (2, 5, 8),  # Columnas
            (0, 4, 8), (2, 4, 6)              # Diagonales
        ]
        
        for a, b, c in combinaciones_ganadoras:
            if self.tablero[a] == self.tablero[b] == self.tablero[c] != "":
                self.combinacion_ganadora = (a, b, c)
                return True
        return False

    def resaltar_ganador(self):
        """Resalta la combinación ganadora"""
        if hasattr(self, 'combinacion_ganadora'):
            for indice in self.combinacion_ganadora:
                self.botones[indice]["bg"] = "#ffd700"

    def reiniciar_juego(self):
        """Reinicia el tablero pero mantiene los puntos"""
        self.jugador_actual = "X"
        self.tablero = [""] * 9
        self.juego_activo = True
        
        for boton in self.botones:
            boton.config(
                text="",
                bg=self.color_boton,
                fg=self.color_texto,
                state="normal"
            )
        
        self.label_turno["text"] = f"🎯 Turno: {self.jugador1_nombre}"

    def nueva_partida(self):
        """Reinicia todo incluyendo puntos y guarda en historial"""
        # Solo guardar si hubo partidas jugadas
        if self.partidas_jugadas > 0:
            self.guardar_historial()
        
        self.puntos_jugador1 = 0
        self.puntos_jugador2 = 0
        self.partidas_jugadas = 0
        self.actualizar_marcador()
        self.reiniciar_juego()

    def actualizar_marcador(self):
        """Actualiza el marcador de puntos"""
        self.label_jugador1["text"] = f"{self.jugador1_nombre} (X): {self.puntos_jugador1}"
        self.label_jugador2["text"] = f"{self.jugador2_nombre} (O): {self.puntos_jugador2}"

    def guardar_historial(self):
        """Guarda el resultado final de la partida en el historial JSON"""
        # Leer historial existente
        historial = []
        if os.path.exists(self.archivo_historial):
            try:
                with open(self.archivo_historial, 'r', encoding='utf-8') as f:
                    historial = json.load(f)
            except:
                historial = []
        
        # Determinar ganador
        if self.puntos_jugador1 > self.puntos_jugador2:
            ganador = self.jugador1_nombre
            resultado = "Victoria"
        elif self.puntos_jugador2 > self.puntos_jugador1:
            ganador = self.jugador2_nombre
            resultado = "Victoria"
        else:
            ganador = "Empate"
            resultado = "Empate"
        
        # Crear nuevo registro
        registro = {
            "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "jugador1": self.jugador1_nombre,
            "jugador2": self.jugador2_nombre,
            "ganador": ganador,
            "resultado": resultado,
            "puntaje_j1": self.puntos_jugador1,
            "puntaje_j2": self.puntos_jugador2,
            "rondas_jugadas": self.partidas_jugadas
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
        """Muestra el historial de partidas en una ventana nueva"""
        ventana_historial = tk.Toplevel(self.root)
        ventana_historial.title("📊 Historial de Partidas")
        ventana_historial.configure(bg=self.color_fondo)
        ventana_historial.geometry("700x500")
        
        # Título
        titulo = tk.Label(
            ventana_historial,
            text="📊 HISTORIAL DE PARTIDAS 📊",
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
                    for i, partida in enumerate(reversed(historial), 1):
                        texto = f"{'='*60}\n"
                        texto += f"PARTIDA #{len(historial) - i + 1}\n"
                        texto += f"{'='*60}\n"
                        texto += f"📅 Fecha: {partida['fecha']}\n"
                        texto += f"👥 Jugadores: {partida['jugador1']} vs {partida['jugador2']}\n"
                        texto += f"🏆 Ganador: {partida['ganador']}\n"
                        texto += f"🎮 Rondas jugadas: {partida.get('rondas_jugadas', 'N/A')}\n"
                        texto += f"📊 Puntaje Final: {partida['jugador1']} ({partida['puntaje_j1']}) - "
                        texto += f"{partida['jugador2']} ({partida['puntaje_j2']})\n\n"
                        text_historial.insert(tk.END, texto)
                    
                    # Estadísticas generales
                    text_historial.insert(tk.END, f"\n{'='*60}\n")
                    text_historial.insert(tk.END, f"📈 TOTAL DE PARTIDAS REGISTRADAS: {len(historial)}\n")
                    text_historial.insert(tk.END, f"{'='*60}\n")
                else:
                    text_historial.insert(tk.END, "📭 No hay partidas guardadas aún.\n\n")
                    text_historial.insert(tk.END, "💡 Juega algunas rondas y presiona 'Nueva Partida'\n")
                    text_historial.insert(tk.END, "   para guardar los resultados en el historial.")
            except Exception as e:
                text_historial.insert(tk.END, f"❌ Error al leer historial: {e}\n")
        else:
            text_historial.insert(tk.END, "📭 No hay partidas guardadas aún.\n\n")
            text_historial.insert(tk.END, "💡 Juega algunas rondas y presiona 'Nueva Partida'\n")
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
        """Limpia todo el historial de partidas"""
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

    def mostrar_opciones_fin_ronda(self, mensaje):
        """Muestra ventana con opciones al terminar una ronda"""
        ventana_opciones = tk.Toplevel(self.root)
        ventana_opciones.title("🎮 Fin de Ronda")
        ventana_opciones.configure(bg=self.color_fondo)
        ventana_opciones.geometry("450x350")
        ventana_opciones.resizable(False, False)
        
        # Centrar ventana
        ventana_opciones.transient(self.root)
        ventana_opciones.grab_set()
        
        # Título
        titulo = tk.Label(
            ventana_opciones,
            text="🎉 FIN DE RONDA 🎉",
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
        
        # Marcador actual
        frame_marcador = tk.Frame(ventana_opciones, bg=self.color_panel, relief=tk.RAISED, bd=3)
        frame_marcador.pack(pady=15, padx=30, fill=tk.X)
        
        label_marcador = tk.Label(
            frame_marcador,
            text=f"📊 MARCADOR ACTUAL\n\n{self.jugador1_nombre}: {self.puntos_jugador1}  vs  {self.jugador2_nombre}: {self.puntos_jugador2}",
            font=("Arial", 12, "bold"),
            bg=self.color_panel,
            fg="#ffd700"
        )
        label_marcador.pack(pady=15)
        
        # Frame de botones
        frame_botones = tk.Frame(ventana_opciones, bg=self.color_fondo)
        frame_botones.pack(pady=20)
        
        # Botón Reanudar
        boton_reanudar = tk.Button(
            frame_botones,
            text="▶️ Reanudar Partida",
            font=("Arial", 12, "bold"),
            bg="#2ecc71",
            fg="white",
            command=lambda: self.reanudar_partida(ventana_opciones),
            padx=25,
            pady=12,
            relief=tk.RAISED,
            bd=3,
            cursor="hand2"
        )
        boton_reanudar.pack(side=tk.LEFT, padx=5)
        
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
        boton_ver_historial.pack(side=tk.LEFT, padx=5)

    def reanudar_partida(self, ventana):
        """Cierra la ventana de opciones y reinicia el tablero"""
        ventana.destroy()
        self.reiniciar_juego()

    def ver_historial_desde_opciones(self, ventana_opciones):
        """Abre el historial y mantiene la ventana de opciones"""
        self.mostrar_historial()

def main():
    root = tk.Tk()
    root.resizable(False, False)
    tres_en_raya = TresEnRaya(root)
    root.mainloop()

def iniciar_juego():
    """Función para iniciar el juego desde el menú principal"""
    root = tk.Tk()
    root.resizable(False, False)
    tres_en_raya = TresEnRaya(root)
    root.mainloop()

if __name__ == '__main__':
    main()
    