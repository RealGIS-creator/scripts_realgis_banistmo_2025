import pandas as pd
import re
import unicodedata

# --- Quitar tildes ---


def quitar_tildes(texto):
    if pd.isnull(texto):
        return ""
    return ''.join(c for c in unicodedata.normalize('NFD', str(texto)) if unicodedata.category(c) != 'Mn')


# --- Archivos ---
archivo_direcciones = "C:/Users/ACER/Documents/JUANTORRES/BANITSMO/DATA_BANISTMO/SCRIPTS/Direcciones/Direcciones_limpias.xlsx"
archivo_corregimientos = "C:/Users/ACER/Documents/JUANTORRES/BANITSMO/DATA_BANISTMO/SCRIPTS/Direcciones/corregimientos.xlsx"
archivo_salida = "C:/Users/ACER/Documents/JUANTORRES/BANITSMO/DATA_BANISTMO/SCRIPTS/Direcciones/Direcciones_limpias_sin_unidad.xlsx"

# --- Cargar datos ---
df = pd.read_excel(archivo_direcciones, sheet_name=1)
df_corr = pd.read_excel(archivo_corregimientos)

# --- Normalizar corregimientos ---
corregimientos = set(df_corr['corregimiento'].dropna().apply(
    quitar_tildes).str.strip().str.upper().tolist())

# --- Frases que protegen: si están justo antes, no se elimina el corregimiento ---
frases_protegidas = [
    "VALLE DE", "URBANIZACION", "BARRIO", "ZONA", "AV", "PARQUE",
    "ALTOS DE", "CERRO", "VIA", "VISTA", "VILLA", "RESIDENCIAL"
]

# --- Función principal ---


def limpiar_y_rastrear(direccion):
    if pd.isnull(direccion):
        return "", ""

    original = str(direccion).upper()
    sin_tildes = quitar_tildes(original)

    partes = [p.strip() for p in sin_tildes.split(',')]
    resultado = []
    encontrados = []

    i = 0
    while i < len(partes):
        parte = partes[i]

        # Evaluar combinación con siguiente parte si es posible
        combinada = parte
        if i + 1 < len(partes):
            siguiente = partes[i + 1]
            combinada_con_siguiente = f"{parte} {siguiente}".strip()

            # Verifica si la parte actual es una frase protegida y la siguiente es un corregimiento
            for frase in frases_protegidas:
                if parte.endswith(frase):
                    if siguiente in corregimientos:
                        # No eliminar corregimiento, se protege como frase completa
                        resultado.append(f"{parte}, {siguiente}")
                        i += 2
                        break
            else:
                # Si no fue protegido, revisar si es corregimiento
                if parte in corregimientos:
                    encontrados.append(parte)
                else:
                    resultado.append(parte)
                i += 1
        else:
            if parte in corregimientos:
                encontrados.append(parte)
            else:
                resultado.append(parte)
            i += 1

    direccion_limpia = ', '.join(resultado).strip(' ,')
    corregimientos_encontrados = ', '.join(dict.fromkeys(encontrados))

    return direccion_limpia, corregimientos_encontrados


# --- Aplicar al DataFrame ---
df[["direccion_sin_corregimiento", "corregimientos_encontrados"]] = df["direccion_final_filtrada"].apply(
    lambda x: pd.Series(limpiar_y_rastrear(x))
)

# --- Guardar archivo ---
df.to_excel(archivo_salida, index=False)

print("✅ Archivo generado correctamente:", archivo_salida)
