import fitz  # PyMuPDF
import re
import pandas as pd

# Ruta del archivo PDF (archivo en la misma carpeta)
ruta_pdf ='RUP Ingeplan 17-07-2025.pdf'
#ruta_pdf ='RUP.pdf'
#Codigos que pide el pliego

#columna=['80101600','81101500','81102200','81141600']
#columna=['80101500', '80101600', '84111600']
#POT VALLE
#columna=["60103400","70131700","77101500","77101600","80101600","80101500","81101500","81102600","81111700","81121500","81131500","81151600","81151700","93141900","93142000","93142100"]
#calera
#columna=['81112000', '80101600', '81131500', '81141500', '81151600']
cantidad=5
columna=['80101500','80101600','80111600','80141500','81131500','84101500','93141500','93141600','93151500']
#Ingresar los contratos que quiero ver
#quiero_Ver=list(range(1, 150))
quiero_Ver=[25,82,95,117]


#Eliminar codigos repetidos
columna = list(dict.fromkeys(columna))

#Quitar espacios en blanco
for c in columna:
    c.replace(' ','')


#Funcion para leer el texto del PDF
def leer_pdf(ruta_pdf):
    # Abre el documento PDF
    documento = fitz.open(ruta_pdf)
    
    # Extrae texto de cada página
    texto_completo = ""
    for numero_pagina in range(len(documento)):
        pagina = documento.load_page(numero_pagina)
        texto = pagina.get_text()
        texto_completo += texto
    
    return texto_completo

#Función para filtrar las lineas que tengan una palabra clave
def limpiar_texto_por_linea(texto,palabras_clave):
    # Convertir el texto en una lista de líneas
    lineas = texto.split("\n")
    
    # Filtrar las líneas que no contienen las palabras clave
    lineas_limpias = [
        linea for linea in lineas if not any(palabra in linea for palabra in palabras_clave)
    ]
    
    # Unir las líneas limpias en un solo texto
    texto_limpio = "\n".join(lineas_limpias)
    
    return texto_limpio

#Función para exportar el texto en un .txt
def exportar_a_txt(texto, nombre_archivo):
    with open(nombre_archivo, 'w', encoding='utf-8') as archivo:
        archivo.write(texto)

#Función para separar un string en varios segmentos de igual longitud
def dividir_string(texto, longitud):
    segmentos = []
    for i in range(0, len(texto), longitud):
        segmento = texto[i:i+longitud]
        segmentos.append(segmento)
    return segmentos



# Leer y extraer texto del PDF
texto = leer_pdf(ruta_pdf)

# Palabras clave o patrones a eliminar
palabras_clave = [
    "CAMARA DE COMERCIO DE BOGOTA",
    "SEDE VIRTUAL",
    "CÓDIGO VERIFICACIÓN:",
    "HORA",
    "PÁGINA:"]
  
texto = limpiar_texto_por_linea(texto,palabras_clave)

# Convertir el texto en un solo string sin saltos de línea
texto = texto.replace("\n", "")
#Cambia los espacios de todo el texto
texto=re.sub(r"\s+", " ", texto)
texto=texto.replace("* * * * * * * * * * * * * * * * * * * * * *","")

#Dividir el texto separando cada contrato
palabra_clave = "CONSECUTIVO"
resultado = texto.split(palabra_clave)
resultado.pop(0)

#Definir la cantidad de contratos encontrada
cantidad_contratos=len(resultado)

resultado[cantidad_contratos-1]=resultado[cantidad_contratos-1].split("ESTA INFORMACIÓN")[0]
numero=[]
contratista=[]
contratante=[]
valor=[]
participacion=[]
codigos=[]
i=1

for resul in resultado:
    #Elimina palabras/frases de cada texto
    frase_a_eliminar=["=====================","*","|SEGM|FAMI|CLAS|PROD|", "|","CONTRATO CELEBRADO POR: CONSORCIO, UNION TEMPORAL O SOCIEDAD EN LAS CUALES EL PROPONENTE TENGAO HAYA TENIDO PARTICIPACION","CONTRATO CELEBRADO POR: PROPONENTE",
                      "CONTRATO CELEBRADO POR: CONSORCIO, UNION TEMPORAL O SOCIEDAD EN LAS CUALES EL PROPONENTE TENGA O HAYA TENIDO PARTICIPACION","CONTRATO CELEBRADO POR: ACCIONISTA, SOCIO O CONSTITUYENTE DEL PROPONENTE","ACCIONISTA, SOCIO O CONSTITUYENTE DEL PROPONENTECONSORCIO, UNION TEMPORAL O SOCIEDAD EN LAS CUALES EL PROPONENTE TENGAO HAYA TENIDO PARTICIPACION",
                      "CONSORCIO, UNION TEMPORAL O SOCIEDAD EN LAS CUALES EL PROPONENTE TENGAO HAYA TENIDO PARTICIPACION"]
    for frase in frase_a_eliminar:
        resul=resul.replace(frase, "")
    #resul=resul.replace('CONTRATO','\n')

    #En cada contrato separa la información de los codigos
    palabra_clave = "CONTRATO EJECUTADO IDENTIFICADO CON EL CLASIFICADOR DE BIENES YSERVICIOS EN EL TERCER NIVEL: "
    dividido= resul.split(palabra_clave)

    #QUITA LOS ESPACIOS EN LOS CODIGOS
    dividido[1]=dividido[1].replace(" ","")

    #organiza la información
    dividido[0]=dividido[0].replace(" DEL REPORTE DEL CONTRATO EJECUTADO: ", "NUMERO: ")
    dividido[0]=dividido[0].replace("NOMBRE DEL ", "\n")
    dividido[0]=dividido[0].replace("VALOR DEL CONTRATO EJECUTADO EXPRESADO EN ", "\n")
    dividido[0]=dividido[0].replace("PORCENTAJE DE PARTICIPACION EN EL VALOR EJECUTADO EN CASO DE CONSORCIOS Y UNIONES TEMPORALES:", "\nPARTICIPACION:")    
    dividido[0]=dividido[0].replace("PORCENTAJE DE PARTICIPACION EN EL VALOR EJECUTADO EN CASO DECONSORCIOS Y UNIONES TEMPORALES:", "\nPARTICIPACION:")
    info=dividido[0].split("\n")

    numero.append(info[0].replace("NUMERO: ",""))
    contratista.append(info[1].replace("CONTRATISTA: ",""))
    contratante.append(info[2].replace("CONTRATANTE: ",""))
    valor.append(info[3].replace("SMMLV:",""))

    if len(info)==5:
        participacion.append(info[4].replace("PARTICIPACION:",""))
    else:
        participacion.append("100,00%")

    dividido[1]=dividido[1].replace('NUMERO',"")
    #Llena una lista con los codigos de cada contrato
    codigos.append(dividido[1])

    #exportar_a_txt(numero[0],'PRUEBA.txt')


#Separa los codigos entre si y crea una lista
codigoslista=[]
for cod in codigos:
    codigoslista.append(dividir_string(cod,8))

#crear una lista con los codigos unicos
lista_aplanada = []
lista_repetida=[] #guarda el numero de RUP al que pertenece cada codigo
for i,sublista in enumerate(codigoslista):
    for elemento in sublista:
        lista_aplanada.append(elemento)
        lista_repetida.append(numero[i])

codigos_unicos=list(set(lista_aplanada))

# Crear una lista de diccionarios vacíos
contratos = [{} for _ in range(cantidad_contratos)]

# Agregar claves y valores a cada diccionario en la lista
clave=0
for contrato in contratos:
    contrato["Numero"] = numero[clave]
    contrato["Contratista"] = contratista[clave]
    contrato["Contratante"] = contratante[clave]
    contrato["Valor [SMMLV]"] = valor[clave]
    contrato["Participacion"] = participacion[clave]
    clave=clave+1

# Crear un DataFrame con pandas
data = {
    "Numero": lista_repetida,
    "Codigo": lista_aplanada,
}

df_contratos=pd.DataFrame(contratos)
df_codigos = pd.DataFrame(data)
df_codigos.to_csv("codigos.csv", index=True)
df_codigos_pivot = df_codigos.pivot_table(index='Numero', columns='Codigo', aggfunc='size', fill_value=0) > 0

# Exportar el DataFrame
df_codigos_pivot.to_csv("tabla_codigos.csv", index=True)
df_contratos.to_csv("tabla_contratos.csv", encoding='utf-8', index=False)

#Importar el DataFrame
codigos=pd.read_csv("tabla_codigos.csv")
contratos=pd.read_csv("tabla_contratos.csv")


columna2=[]
#Codigos que hay en el RUP
for elem in columna:
    if elem in codigos_unicos:
        columna2.append(elem)

#Filtrar las filas donde al menos x columnas sean true
filtered_df = codigos[codigos[columna2].sum(axis=1)>=cantidad]
lista=['Numero']+columna2
filtered_df_codigos = filtered_df[lista]


df_contratos_filtrado = contratos[contratos['Numero'].isin(filtered_df['Numero'])]
df_merged = pd.merge(df_contratos_filtrado,filtered_df_codigos, on='Numero', how='inner')
                     
if quiero_Ver!=[]:
    df_merged =df_merged[df_merged['Numero'].isin(quiero_Ver)]

df_merged.to_csv("Contratos_sirven.csv", index=True)

if df_merged.empty:
    print('El contrato no cumple con los códigos requeridos')
# Procesar cada fila del DataFrame
for index, row in df_merged.iterrows():
    codigos = [codigo for codigo in df_merged.columns[5:] if row[codigo]]
    print(f"Numero: {row['Numero']}")
    print(f"Contratista: {row['Contratista']}")
    print(f"Contratante: {row['Contratante']}")
    print(f"Valor [SMMLV]: {row['Valor [SMMLV]']}")
    print(f"Participacion: {row['Participacion']}")
    print(f"Codigos: {' '.join(codigos)}")
    print()  # Línea en blanco entre registros