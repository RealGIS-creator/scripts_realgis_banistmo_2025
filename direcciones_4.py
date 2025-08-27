import pandas as pd
import re
import unicodedata
from tqdm import tqdm

# --- Activar barra de progreso ---
tqdm.pandas()

# --- Función para quitar tildes ---


def quitar_tildes(texto):
    if pd.isnull(texto):
        return ""
    return ''.join(
        c for c in unicodedata.normalize('NFD', str(texto))
        if unicodedata.category(c) != 'Mn'
    )


# --- Archivos ---
archivo_direcciones = "C:/Users/ACER/Documents/JUANTORRES/BANITSMO/DATA_BANISTMO/SCRIPTS/Direcciones/Direcciones_limpias_sin_unidad.xlsx"
archivo_corregimientos = "C:/Users/ACER/Documents/JUANTORRES/BANITSMO/DATA_BANISTMO/SCRIPTS/Direcciones/corregimientos.xlsx"
archivo_salida = "C:/Users/ACER/Documents/JUANTORRES/BANITSMO/DATA_BANISTMO/SCRIPTS/Direcciones/Direcciones_limpias_final.xlsx"

# --- Leer archivos ---
df_direcciones = pd.read_excel(archivo_direcciones)
df_corr = pd.read_excel(archivo_corregimientos)

# --- Preparar corregimientos ---
corregimientos = df_corr['corregimiento'].dropna().apply(
    quitar_tildes).str.upper().str.strip().tolist()
corregimientos_set = set(corregimientos)

# --- Palabras clave ---
palabras_clave = ["VIA", "CALLE", "AVENIDA", "AV", "VILLA",
                  "VALLE", "URBANIZACION", "ENTRADA", "LOTE", "PH"]

# --- Patrón protegido ---
frase_patron = re.compile(r'\b(?:' + '|'.join(palabras_clave) +
                          r')\s+(?:DE\s+)?(?:[\w]+(?:\s+DE)?\s*){1,4}', re.IGNORECASE)

# --- Función de limpieza con protección ---


def limpiar_direccion_final(direccion):
    texto = quitar_tildes(str(direccion)).upper()
    protegidas = {}

    for i, match in enumerate(re.finditer(frase_patron, texto)):
        frase = match.group().strip()
        palabras = frase.split()
        for j in range(1, min(5, len(palabras)) + 1):
            posible_corr = " ".join(palabras[-j:])
            if posible_corr in corregimientos_set:
                marcador = f"__PROTEGIDO_{i}__"
                texto = texto.replace(frase, marcador)
                protegidas[marcador] = frase
                break

    encontrados = []
    for correg in corregimientos:
        patron_corr = rf'\b{re.escape(correg)}\b'
        texto, n = re.subn(patron_corr, '', texto)
        if n > 0:
            encontrados.append(correg)

    for marcador, frase in protegidas.items():
        texto = texto.replace(marcador, frase)

    texto = re.sub(r'\s+', ' ', texto)
    texto = re.sub(r',+', ',', texto).strip(', ').strip()

    return texto, ", ".join(sorted(set(encontrados)))


# --- Aplicar con barra de progreso ---
resultado = df_direcciones['direccion_sin_corregimiento'].progress_apply(
    lambda x: pd.Series(limpiar_direccion_final(x), index=[
                        "direccion_limpieza_final", "corregimientos_eliminados"])
)

# --- Guardar resultado ---
df_resultado = pd.concat([df_direcciones, resultado], axis=1)
df_resultado.to_excel(archivo_salida, index=False)

print("✅ Archivo generado correctamente:", archivo_salida)
