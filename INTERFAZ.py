import fitz  # PyMuPDF
import re
import pandas as pd
from tkinter import Tk
from tkinter.filedialog import askopenfilename
import sys

# Función para seleccionar el archivo PDF
def seleccionar_archivo():
    Tk().withdraw()  # Ocultar la ventana principal de tkinter
    ruta_pdf = askopenfilename(title="Seleccione el archivo PDF", filetypes=[("PDF files", "*.pdf")])
    return ruta_pdf

# Solicitar entradas del usuario
def solicitar_entradas():
    ruta_pdf = seleccionar_archivo()
    if not ruta_pdf:
        print("No se seleccionó ningún archivo.")
        sys.exit()

    columna = input("Ingrese los códigos separados por comas (ej. 80101500,80121600): ").split(',')
    cantidad = int(input("Ingrese la cantidad de códigos requeridos: "))
    quiero_Ver = input("Ingrese los números de los contratos que desea ver separados por comas (deje vacío para ver todos): ")
    quiero_Ver = [int(num) for num in quiero_Ver.split(',')] if quiero_Ver else []

    return ruta_pdf, columna, cantidad, quiero_Ver

# Resto del código (sin cambios)
def leer_pdf(ruta_pdf):
    documento = fitz.open(ruta_pdf)
    texto_completo = ""
    for numero_pagina in range(len(documento)):
        pagina = documento.load_page(numero_pagina)
        texto = pagina.get_text()
        texto_completo += texto
    return texto_completo

def limpiar_texto_por_linea(texto, palabras_clave):
    lineas = texto.split("\n")
    lineas_limpias = [linea for linea in lineas if not any(palabra in linea for palabra in palabras_clave)]
    texto_limpio = "\n".join(lineas_limpias)
    return texto_limpio

def exportar_a_txt(texto, nombre_archivo):
    with open(nombre_archivo, 'w', encoding='utf-8') as archivo:
        archivo.write(texto)

def dividir_string(texto, longitud):
    segmentos = []
    for i in range(0, len(texto), longitud):
        segmento = texto[i:i+longitud]
        segmentos.append(segmento)
    return segmentos

# Solicitar entradas del usuario
ruta_pdf, columna, cantidad, quiero_Ver = solicitar_entradas()

# Eliminar códigos repetidos y espacios en blanco
columna = list(dict.fromkeys(columna))
columna = [c.replace(' ', '') for c in columna]

# Leer y extraer texto del PDF
texto = leer_pdf(ruta_pdf)

# Palabras clave o patrones a eliminar
palabras_clave = [
    "CAMARA DE COMERCIO DE BOGOTA",
    "SEDE VIRTUAL",
    "CÓDIGO VERIFICACIÓN:",
    "HORA",
    "PÁGINA:"
]

texto = limpiar_texto_por_linea(texto, palabras_clave)
texto = texto.replace("\n", "")
texto = re.sub(r"\s+", " ", texto)
texto = texto.replace("* * * * * * * * * * * * * * * * * * * * * *", "")

# Dividir el texto separando cada contrato
palabra_clave = "CONSECUTIVO"
resultado = texto.split(palabra_clave)
resultado.pop(0)

# Definir la cantidad de contratos encontrada
cantidad_contratos = len(resultado)
resultado[cantidad_contratos-1] = resultado[cantidad_contratos-1].split("ESTA INFORMACIÓN")[0]

numero = []
contratista = []
contratante = []
valor = []
participacion = []
codigos = []

for resul in resultado:
    frase_a_eliminar = [
        "=====================", "*", "|SEGM|FAMI|CLAS|PROD|", "|",
        "CONTRATO CELEBRADO POR: CONSORCIO, UNION TEMPORAL O SOCIEDAD EN LAS CUALES EL PROPONENTE TENGAO HAYA TENIDO PARTICIPACION",
        "CONTRATO CELEBRADO POR: PROPONENTE",
        "CONTRATO CELEBRADO POR: CONSORCIO, UNION TEMPORAL O SOCIEDAD EN LAS CUALES EL PROPONENTE TENGA O HAYA TENIDO PARTICIPACION",
        "CONTRATO CELEBRADO POR: ACCIONISTA, SOCIO O CONSTITUYENTE DEL PROPONENTE",
        "ACCIONISTA, SOCIO O CONSTITUYENTE DEL PROPONENTECONSORCIO, UNION TEMPORAL O SOCIEDAD EN LAS CUALES EL PROPONENTE TENGAO HAYA TENIDO PARTICIPACION",
        "CONSORCIO, UNION TEMPORAL O SOCIEDAD EN LAS CUALES EL PROPONENTE TENGAO HAYA TENIDO PARTICIPACION"
    ]
    for frase in frase_a_eliminar:
        resul = resul.replace(frase, "")

    palabra_clave = "CONTRATO EJECUTADO IDENTIFICADO CON EL CLASIFICADOR DE BIENES YSERVICIOS EN EL TERCER NIVEL: "
    dividido = resul.split(palabra_clave)
    dividido[1] = dividido[1].replace(" ", "")

    dividido[0] = dividido[0].replace(" DEL REPORTE DEL CONTRATO EJECUTADO: ", "NUMERO: ")
    dividido[0] = dividido[0].replace("NOMBRE DEL ", "\n")
    dividido[0] = dividido[0].replace("VALOR DEL CONTRATO EJECUTADO EXPRESADO EN ", "\n")
    dividido[0] = dividido[0].replace("PORCENTAJE DE PARTICIPACION EN EL VALOR EJECUTADO EN CASO DE CONSORCIOS Y UNIONES TEMPORALES:", "\nPARTICIPACION:")
    dividido[0] = dividido[0].replace("PORCENTAJE DE PARTICIPACION EN EL VALOR EJECUTADO EN CASO DECONSORCIOS Y UNIONES TEMPORALES:", "\nPARTICIPACION:")
    info = dividido[0].split("\n")

    numero.append(info[0].replace("NUMERO: ", ""))
    contratista.append(info[1].replace("CONTRATISTA: ", ""))
    contratante.append(info[2].replace("CONTRATANTE: ", ""))
    valor.append(info[3].replace("SMMLV:", ""))

    if len(info) == 5:
        participacion.append(info[4].replace("PARTICIPACION", ""))
    else:
        participacion.append("100,00%")

    dividido[1] = dividido[1].replace('NUMERO', "")
    codigos.append(dividido[1])

codigoslista = []
for cod in codigos:
    codigoslista.append(dividir_string(cod, 8))

lista_aplanada = []
lista_repetida = []
for i, sublista in enumerate(codigoslista):
    for elemento in sublista:
        lista_aplanada.append(elemento)
        lista_repetida.append(numero[i])

codigos_unicos = list(set(lista_aplanada))

contratos = [{} for _ in range(cantidad_contratos)]
clave = 0
for contrato in contratos:
    contrato["Numero"] = numero[clave]
    contrato["Contratista"] = contratista[clave]
    contrato["Contratante"] = contratante[clave]
    contrato["Valor [SMMLV]"] = valor[clave]
    contrato["Participacion"] = participacion[clave]
    clave = clave + 1

data = {
    "Numero": lista_repetida,
    "Codigo": lista_aplanada,
}

df_contratos = pd.DataFrame(contratos)
df_codigos = pd.DataFrame(data)
df_codigos.to_csv("codigos.csv", index=True)
df_codigos_pivot = df_codigos.pivot_table(index='Numero', columns='Codigo', aggfunc='size', fill_value=0) > 0

df_codigos_pivot.to_csv("tabla_codigos.csv", index=True)
df_contratos.to_csv("tabla_contratos.csv", encoding='utf-8', index=False)

codigos = pd.read_csv("tabla_codigos.csv")
contratos = pd.read_csv("tabla_contratos.csv")

columna2 = []
for elem in columna:
    if elem in codigos_unicos:
        columna2.append(elem)

filtered_df = codigos[codigos[columna2].sum(axis=1) >= cantidad]
lista = ['Numero'] + columna2
filtered_df_codigos = filtered_df[lista]

df_contratos_filtrado = contratos[contratos['Numero'].isin(filtered_df['Numero'])]
df_merged = pd.merge(df_contratos_filtrado, filtered_df_codigos, on='Numero', how='inner')

if quiero_Ver:
    df_merged = df_merged[df_merged['Numero'].isin(quiero_Ver)]

df_merged.to_csv("Contratos_sirven.csv", index=True)

if df_merged.empty:
    print('El contrato no cumple con los códigos requeridos')

for index, row in df_merged.iterrows():
    codigos = [codigo for codigo in df_merged.columns[5:] if row[codigo]]
    print(f"Numero: {row['Numero']}")
    print(f"Contratista: {row['Contratista']}")
    print(f"Contratante: {row['Contratante']}")
    print(f"Valor [SMMLV]: {row['Valor [SMMLV]']}")
    print(f"Participacion: {row['Participacion']}")
    print(f"Codigos: {' '.join(codigos)}")
    print()