import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
import fitz  # PyMuPDF
import re
import pandas as pd

class PDFProcessorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Procesador de PDF")
        
        # Elementos de la interfaz
        self.label = tk.Label(root, text="Cargar archivo PDF:")
        self.label.pack()

        self.load_button = tk.Button(root, text="Cargar PDF", command=self.load_pdf)
        self.load_button.pack()

        self.codes_label = tk.Label(root, text="Ingrese los códigos separados por comas:")
        self.codes_label.pack()

        self.codes_entry = tk.Entry(root, width=50)
        self.codes_entry.pack()

        self.process_button = tk.Button(root, text="Procesar PDF", command=self.process_pdf)
        self.process_button.pack()

        self.result_area = scrolledtext.ScrolledText(root, width=80, height=20)
        self.result_area.pack()

    def load_pdf(self):
        self.pdf_path = filedialog.askopenfilename(filetypes=[("PDF files", "*.pdf")])
        if self.pdf_path:
            messagebox.showinfo("Archivo Cargado", "PDF cargado con éxito!")

    def process_pdf(self):
        if not hasattr(self, 'pdf_path'):
            messagebox.showwarning("Advertencia", "Primero cargue un archivo PDF.")
            return

        # Obtener códigos desde la entrada
        codes_input = self.codes_entry.get()
        self.columna = [code.strip() for code in codes_input.split(",") if code.strip()]
        self.cantidad = 1  # Ajusta este valor según tus necesidades

        # Aquí llamas a tus funciones de procesamiento y obtienes los resultados
        try:
            resultado = self.process_pdf_data(self.pdf_path)
            self.display_results(resultado)
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def process_pdf_data(self, ruta_pdf):
        # Inserta aquí la lógica de procesamiento del PDF (la que ya tienes)
        # Por ejemplo, llamar a leer_pdf, limpiar_texto_por_linea, etc.
        
        # Este es un espacio para colocar tu código de procesamiento
        # Recuerda adaptar la lógica para que retorne los resultados que quieras mostrar.
        
        texto = self.leer_pdf(ruta_pdf)
        palabras_clave = [
            "CAMARA DE COMERCIO DE BOGOTA",
            "SEDE VIRTUAL",
            "CÓDIGO VERIFICACIÓN:",
            "HORA",
            "PÁGINA:"
        ]
        texto = self.limpiar_texto_por_linea(texto, palabras_clave)

        # Aquí seguiría el resto de tu lógica de procesamiento
        # Finalmente, retornar el resultado para mostrar
        return "Resultados procesados con éxito!"  # Reemplaza con tu lógica real

    def leer_pdf(self, ruta_pdf):
        documento = fitz.open(ruta_pdf)
        texto_completo = ""
        for numero_pagina in range(len(documento)):
            pagina = documento.load_page(numero_pagina)
            texto = pagina.get_text()
            texto_completo += texto
        return texto_completo

    def limpiar_texto_por_linea(self, texto, palabras_clave):
        lineas = texto.split("\n")
        lineas_limpias = [
            linea for linea in lineas if not any(palabra in linea for palabra in palabras_clave)
        ]
        return "\n".join(lineas_limpias)

    def display_results(self, resultado):
        self.result_area.delete(1.0, tk.END)  # Limpiar el área de resultados
        self.result_area.insert(tk.END, resultado)  # Insertar resultados


# Crear la ventana principal
root = tk.Tk()
app = PDFProcessorApp(root)
root.mainloop()
