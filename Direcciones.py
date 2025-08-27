import pandas as pd
import re

# --- Elimina frases administrativas completas ---


def limpiar_admin(direccion):
    # Convertimos todo a mayúsculas para evitar problemas con el patrón
    direccion = direccion.upper()

    # Eliminar frases completas con múltiples palabras
    direccion = re.sub(
        r'\bDISTRITO\s+(?:DE\s+)?[A-ZÁÉÍÓÚÑ ]{2,}\b', '', direccion)
    direccion = re.sub(
        r'\bPROVINCIA\s+(?:DE\s+)?[A-ZÁÉÍÓÚÑ ]{2,}\b', '', direccion)
    direccion = re.sub(
        r'\bCORREGIMIENTO\s+(?:DE\s+)?[A-ZÁÉÍÓÚÑ ]{2,}\b', '', direccion)

    # Frases tipo "DISTRITO DE SAN MIGUELITO"
    direccion = re.sub(r'\bDISTRITO DE [A-ZÁÉÍÓÚÑ ]+\b', '', direccion)
    direccion = re.sub(r'\bPROVINCIA DE [A-ZÁÉÍÓÚÑ ]+\b', '', direccion)

    # Países o palabras irrelevantes
    direccion = re.sub(
        r'\b(REPÚBLICA DE PANAMÁ|PANAMÁ OESTE|PANAMA OESTE|PANAMÁ ESTE|PANAMA|CANADÁ|USA)\b', '', direccion)

    # Quitar "PANAMÁ" si está sola y no está precedida por "DE"
    direccion = re.sub(r'(?<!DE )\bPANAMÁ\b(?![\w])', '', direccion)

    # Quitar coma final si va seguida de PANAMÁ
    direccion = re.sub(r',\s*PANAMÁ\s*$', '', direccion)

    # Eliminar espacios duplicados y comas extra
    direccion = re.sub(r'\s{2,}', ' ', direccion)
    direccion = re.sub(r',\s*,', ',', direccion)
    direccion = re.sub(r'^,|,$', '', direccion)

    return direccion.strip()

# --- Capitaliza palabras respetando siglas ---


def capitalizar(texto):
    palabras = texto.strip().split()
    return " ".join([p.capitalize() if not p.isupper() else p for p in palabras])

# --- Extrae las partes útiles y las ordena ---


def extraer_partes_utiles(direccion):
    direccion = str(direccion).upper()
    direccion = limpiar_admin(direccion)

    # Separamos por coma y limpiamos
    partes = [p.strip() for p in direccion.split(",") if p.strip()]

    # Capitalizamos cada parte manteniendo el orden original
    partes_utiles = [capitalizar(parte) for parte in partes]

    return ", ".join(partes_utiles)


# --- Leer archivo ---
df = pd.read_excel(
    "C:/Users/ACER/Documents/JUANTORRES/BANITSMO/DATA_BANISTMO/SCRIPTS/Direcciones/PLANTILLA_BUSQUEDA_31072025.xlsx")

# --- Aplicar función ---
df["direccion_limpia"] = df["Direccion"].apply(extraer_partes_utiles)

# --- Guardar resultado ---
df.to_excel("C:/Users/ACER/Documents/JUANTORRES/BANITSMO/DATA_BANISTMO/SCRIPTS/Direcciones/Direcciones_limpias.xlsx", index=False)

print("✅ Direcciones limpias con 'Panamá' preservado cuando aplica.")
