import pandas as pd
import re

# --- Provincias a eliminar si están al final ---
provincias = [
    "BOCAS DEL TORO", "VERAGUAS", "LOS SANTOS", "HERRERA",
    "PANAMÁ", "PANAMÁ OESTE", "COLÓN", "CHIRIQUÍ",
    "DARIÉN", "COCLÉ", "CHITRÉ", "PENONOMÉ"
]

# --- Función que elimina la provincia si está al final ---


def eliminar_provincia_final(direccion):
    direccion = str(direccion).strip()
    for provincia in provincias:
        patron = r',?\s*' + re.escape(provincia) + r'\s*$'
        direccion = re.sub(patron, '', direccion, flags=re.IGNORECASE)
    return direccion.strip(", ").strip()


# --- Ruta del archivo original que ya tiene 'direccion_limpia' ---
archivo = "C:/Users/ACER/Documents/JUANTORRES/BANITSMO/DATA_BANISTMO/SCRIPTS/Direcciones/Direcciones_limpias.xlsx"

# --- Leer el archivo ---
df = pd.read_excel(archivo)

# --- Aplicar el segundo filtro ---
df["direccion_final_filtrada"] = df["direccion_limpia"].apply(
    eliminar_provincia_final)

# --- Guardar en una nueva hoja llamada 'Filtrado Final' ---
with pd.ExcelWriter(archivo, mode="a", engine="openpyxl", if_sheet_exists="replace") as writer:
    df.to_excel(writer, sheet_name="Filtrado Final", index=False)

print("✅ Listo: las direcciones finales están en la hoja 'Filtrado Final'")
