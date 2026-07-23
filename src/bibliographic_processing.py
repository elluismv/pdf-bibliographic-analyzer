#----- Importar Librerias
import fitz 
import pandas as pd
import re
import regex
import unicodedata

def extraer_texto_pdf(pdf_path):
    texto = ""

    documento = fitz.open(pdf_path)

    for pagina in documento:
        texto += pagina.get_text()

    return texto

def dividir_texto(texto):
  # ---- Limpieza Lineas Vacias
  lineas = texto.splitlines()
  lineas = [l.strip() for l in lineas if l.strip()]

  #---- Expresión Detecta Subtitulo "REFERENCIAS BIBLIOG´RAFICAS(O SIMILARES)"
  patron_refs = re.compile(
    r"""
    ^
    (?:[IVXLCDM]+\s*[\.\-:]?\s*)?
    (
        referencias
        |
        referencias\s+bibliogr[aá]ficas
        |
        bibliograf[ií]a
        |
        bibliograf[ií]a\s+o\s+referencias
    )
    \s*[\.\-:]?
    $
    """,
    re.IGNORECASE | re.VERBOSE)

  #---- Expresión Detecta Subtitulo "ANEXOS"
  patron_anexo = re.compile(
        r"""
        ^
        (?:[IVXLCDM]+\s*[\.\-:]?\s*)?
        anexos?
        (?:\s+\d+|\s+[A-Z])?
        \s*[\.\-:]?
        $
        """,
        re.IGNORECASE | re.VERBOSE
    )

  # ---- Aplicación Expresiones REGEX
  indice_refs = None

  for i, linea in enumerate(lineas):
      if patron_refs.match(linea):
          indice_refs = i

  if indice_refs is None:
    return texto, ""

  cuerpo = "\n".join(lineas[:indice_refs])
  referencias_lineas = lineas[indice_refs + 1:]

  indice_anexo = None

  for i, linea in enumerate(referencias_lineas):
        if patron_anexo.match(linea):
            indice_anexo = i
            break
  if indice_anexo is not None:
        referencias_lineas = referencias_lineas[:indice_anexo]

  referencias = "\n".join(referencias_lineas)

  return cuerpo, referencias


def procesar_referencias(texto_completo):
  # ---- Limpieza Lineas Vacias
    lineas = texto_completo.splitlines()
    lineas = [l.strip() for l in lineas if l.strip()]

  # ---- Limpieza Caracteres Especificos
    lineas = [
        l for l in lineas
        if not l.startswith("F-50-01")
        and not l.startswith("PROTOCOLO")
        and not l.isdigit()
        and "Firma del alumno" not in l
        and "Nivel de revisión" not in l
        and not l.startswith("XI.")
        and not l.startswith("________")
    ]

    # ---- Inicio: Patron Especifico
    patron_autores_sin_anio = re.compile(
        r'^[A-ZÁÉÍÓÚÜÑ][^\(]+,\s+[A-Z]\.$'  # termina en "A." sin año
    )
    patron_inicial_suelta = re.compile(
        r'^[A-ZÁÉÍÓÚÜÑ]\.\s+\((?:\d{4}|n\.d\.|s\.f\.)'  # empieza con "L. (2021)"
    )

    lineas_unidas = []
    i = 0
    while i < len(lineas):
        linea = lineas[i]
        # Si la línea siguiente empieza con inicial suelta + año,
        # esta línea es la cola de autores de esa referencia
        if (i + 1 < len(lineas)
                and patron_inicial_suelta.match(lineas[i + 1])
                and not re.search(r'\(\d{4}|n\.d\.|s\.f\.', linea)):
            # Unir esta línea con la siguiente
            lineas_unidas.append(linea + " " + lineas[i + 1])
            i += 2
        else:
            lineas_unidas.append(linea)
            i += 1
    # ---- Fin: Patron Especifico
    
    # ---- Función: Detección Inicio & Fin Referencia
    def es_inicio_referencia(linea):
        patron = r'^.+?\((?:\d{4}|s\.f\.|n\.d\.)(?:-[a-z])?[a-z]?(?:, [\w\d\s]+)?\)'
        return re.search(patron, linea) is not None

    # ---- Apliación de Función Detección Inicio & Fin Referencia
    referencias = []
    ref_actual = ""
    for linea in lineas_unidas:
        if es_inicio_referencia(linea):
            if ref_actual:
                referencias.append(ref_actual.strip())
            ref_actual = linea
        else:
            ref_actual += " " + linea

    if ref_actual:
        referencias.append(ref_actual.strip())

    return referencias

def procesar_cuerpo(cuerpo_texto):
    #---- Expresión Robusta Citas Textuales
    patron_citas =r"(?<original>(?:(?:\(|\; ?)(?<author>(?=[^\n\(]*,?[0-9 ]*[^\(\)]*\))(?!:[^\n\(\)\[\]]+\[.*\].*(?:\d{4}[a-z]?|[ns]\.\s?d\.(?:[-–][a-z])?|\d{4}[-–]\d{4}|\d{4}\, ?\w+ \d{1,2}))[^\n\(\)]*?(?:\b\p{Lu}[\p{Ll} \_0-9]+\b,\s+(?:\p{Lu}\.){1,3}\s+(?:(?:&|,|\.\.\.|)\s*)?)*(?:\((?:Eds?\.|Trad\.|Comp\.).*\))?)(?:,?\s*(?<year>\d{4}[a-z]?|[ns]\.\s?d\.(?:[-–][a-z])?|\d{4}[-–]\d{4}|\d{4}\, ?\w+ \d{1,2}))(?:[, ]*pp?\.[\s]*(?<page>\d+[\-–]?\d*))?(?<afteryear>\s*\;\s*\d{1,4}[^\n\)]*\))?(?:, para\.[\s]*(?<paragraph>\d+))?)|(?:(?<pre>(?:[\p{Ll} \_0-9]*)( [\w]{1,6} )?)(?=\.?\p{Lu}\w+)(?<author1>(?<a1>(?:[^\n\(\)\.0-9]+)|(?:(?:[A-Z]\.\s?)?\b\p{Lu}[\p{Ll} \_0-9]+\b\s*et al\.? ?))?(?<a2>\b\p{Lu}[\p{Ll} \_0-9]+\b,\s+(?:\p{Lu}\.){1,3}\s+(?:(?:&|,|\.\.\.|)\s*)?)*(?:\((?:Eds?\.|Trad\.|Comp\.).*\))?)\((?<year1>\d{4}[a-z]?|[ns]\.\s?d\.(?:[-–][a-z])?|\d{4}[\-–]\d{4}|\d{4}\, ?\w+ \d{1,2})\)))"

    set_citas = set()
    contador_citas = {}


    for match in regex.finditer(patron_citas, cuerpo_texto):

        autor = match.group("author") or match.group("author1")
        anio = match.group("year") or match.group("year1")

        # ---- Inicio: Normalización & Limpieza Autores
        if autor and anio:
            autor = autor.lower().strip()
            basura = [
                "según ",
                "de acuerdo con ",
                "fuente:",
                "en donde según "
            ]
            for b in basura:
                autor = autor.replace(b, "")
            autor = autor.strip(" .,:;()[]")

            anio = anio.strip()
            # ---- Fin: Normalización & Limpieza Autores

            clave = (autor, anio)

            if clave in contador_citas:
                contador_citas[clave] += 1
            else:
                contador_citas[clave] = 1

            set_citas.add((autor, anio))
    return set_citas, contador_citas

def obtener_autor_anio_referencia(ref):
  
    anio_match = regex.search(
        r"\(((?:\d{4}|s\.f\.|n\.d\.)(?:-[a-z])?[a-z]?(?:, [\w\d\s]+)?)\)", ref
    )
    if not anio_match:
        return None, None

    
    anio = anio_match.group(1).lower()

    # ---- División Match: Antes de Año y Año
    anio = anio.split(",")[0].strip()

    antes = ref[:anio_match.start()].strip().lower()
    autor = antes.split(",")[0].strip()

    # ---- Quitar Punto Final Autor
    autor = autor.strip(" .")

    return autor, anio


def normalizar_autor(autor_str):
    autor_str = autor_str.lower().strip(" .")

    autor_str = unicodedata.normalize("NFD", autor_str)
    
    autor_str = regex.sub(r"\s*et al\.?", "", autor_str)

    autor_str = regex.split(r"\s*[&,]\s*", autor_str)[0]
    return autor_str.strip()

def referencia_citada(ref, set_citas):
    autor_ref, anio_ref = obtener_autor_anio_referencia(ref)
    if not autor_ref:
        return False
    autor_ref = normalizar_autor(autor_ref)  # ← agregar
    for autor_cita, anio_cita in set_citas:
        if anio_ref == anio_cita:
            if autor_ref == normalizar_autor(autor_cita):  # ← == en lugar de in
                return True
    return False

def contar_citas_referencia(ref, contador_citas):
    autor_ref, anio_ref = obtener_autor_anio_referencia(ref)
    if not autor_ref:
        return 0
    autor_ref = normalizar_autor(autor_ref)  # ← agregar
    total = 0
    for (autor_cita, anio_cita), frecuencia in contador_citas.items():
        if anio_ref == anio_cita:
            if autor_ref == normalizar_autor(autor_cita):  # ← == en lugar de in
                total += frecuencia
    return total

def separar_fuente_doi_url(fuente):
    if not isinstance(fuente, str):
        return "", ""

    fuente = fuente.strip()

    doi_url = ""

    m = re.search(r'https?://doi\.org/[^\s]+', fuente, re.IGNORECASE)

    if not m:
        m = re.search(r'10\.\d{4,9}/[^\s]+', fuente, re.IGNORECASE)

    if not m:
        m = re.search(r'https?://[^\s]+|www\.[^\s]+', fuente, re.IGNORECASE)

    if m:
        doi_url = m.group(0).strip().rstrip(".,)")
        fuente = fuente[:m.start()] + fuente[m.end():]

# quitar volumen(numero)
    fuente = re.sub(
    r',?\s*\d+\s*\(\s*\d+\s*\)',
    '',
    fuente
    )

# quitar páginas: 44-51
    fuente = re.sub(
    r'\b\d+\s*[-–]\s*\d+\b',
    '',
    fuente
    )

# quitar pp. 44-51
    fuente = re.sub(
    r',?\s*pp?\.?\s*\d+\s*[-–]\s*\d+',
    '',
    fuente,
    flags=re.IGNORECASE
    )

# quitar Vol. 3
    fuente = re.sub(
    r',?\s*vol\.?\s*\d+',
    '',
    fuente,
    flags=re.IGNORECASE
    )

# quitar Núm. 2 / No. 2
    fuente = re.sub(
    r',?\s*(núm\.?|num\.?|no\.?)\s*\d+',
    '',
    fuente,
    flags=re.IGNORECASE
    )

# quitar números sueltos finales
    fuente = re.sub(
    r',?\s*\d+\s*\.?$',
    '',
    fuente
    )

# quitar ISSN / ISBN
    fuente = re.sub(
    r'ISSN\s*[\dXx\-]+',
    '',
    fuente,
    flags=re.IGNORECASE
    )

    fuente = re.sub(
    r'ISBN\s*[\dXx\-]+',
    '',
    fuente,
    flags=re.IGNORECASE
    )

# limpiar espacios/comas
    fuente = re.sub(r'\s+', ' ', fuente)
    fuente = re.sub(r',\s*,', ',', fuente)

    fuente = fuente.strip(" .,;:-")

    return fuente, doi_url

def partir_titulo_fuente(resto):
    dentro_parentesis = 0

    for i, c in enumerate(resto):
        if c == "(":
            dentro_parentesis += 1
        elif c == ")":
            dentro_parentesis = max(0, dentro_parentesis - 1)

        elif c == "." and dentro_parentesis == 0:
            titulo = resto[:i].strip()
            fuente = resto[i+1:].strip()
            return titulo, fuente

    return resto.strip(), ""


def crear_dataframe(referencias):
    datos = []

    for ref in referencias:
        #---- Expresión Obtener Año
        anio = re.search(r'\((?:\d{4}|s\.f\.|n\.d\.)(?:-[a-z])?[a-z]?(?:, [\w\d\s]+)?\)', ref)
        anio = anio.group(0) if anio else ""

        # ---- Dividir Antes/Después del Año
        partes = re.split(r'\((?:\d{4}|s\.f\.|n\.d\.)(?:-[a-z])?[a-z]?(?:, [\w\d\s]+)?\)\.?', ref, maxsplit=1)

        autores = partes[0].strip() if len(partes) > 0 else ""
        resto = partes[1].strip() if len(partes) > 1 else ""
        titulo, fuente = partir_titulo_fuente(resto)
        
        fuente, doi_url = separar_fuente_doi_url(fuente)

        datos.append({
            "Referencia": ref,
            "Autores": autores,
            "Año": anio,
            "Titulo": titulo,
            "Fuente": fuente,
            "DOI/URL": doi_url
        })

    df = pd.DataFrame(datos)
    return df

def citas_sin_referencia(df, set_citas):
    # Construir set de claves normalizadas del DataFrame
    claves_referencias = set()
    for _, row in df.iterrows():
        autor_ref, anio_ref = obtener_autor_anio_referencia(row["Referencia"])
        if autor_ref:
            claves_referencias.add((normalizar_autor(autor_ref), anio_ref))

    # Buscar citas que no tienen par en el DataFrame
    huerfanas = []
    for autor_cita, anio_cita in set_citas:
        autor_norm = normalizar_autor(autor_cita)
        if (autor_norm, anio_cita) not in claves_referencias:
            huerfanas.append({
                "Autor_Cita": autor_cita,
                "Año_Cita": anio_cita
            })

    return pd.DataFrame(huerfanas).sort_values("Autor_Cita").reset_index(drop=True)

def procesar_pdf(pdf_path):
  texto = extraer_texto_pdf(pdf_path)
  cuerpo, referencias = dividir_texto(texto)

  referencias_procesada = procesar_referencias(referencias)
  set_citas, contador_citas = procesar_cuerpo(cuerpo)

  df = crear_dataframe(referencias_procesada)

  df["Veces_Citada"] = df["Referencia"].apply(
    lambda x: contar_citas_referencia(x, contador_citas))

  df["Esta_Citada"] = df["Referencia"].apply(
    lambda x: referencia_citada(x, set_citas))

  df_huerfanas = citas_sin_referencia(df, set_citas)

  return df, df_huerfanas




