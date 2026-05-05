import pandas as pd
import os
from pathlib import Path
from dotenv import load_dotenv


def cargar_configuracion():
    """
    Carga las variables de entorno desde .env
    
    Returns:
        tuple: (nombre_archivo, debug_mode)
    """
    load_dotenv()
    nombre_archivo = os.getenv("ARCHIVO_TRANSACCIONES")
    debug_mode = os.getenv("DEBUG", "False").lower() == "true"
    
    return nombre_archivo, debug_mode
    """
    Valida la existencia del archivo CSV y lo lee.
    
    Args:
        nombre_archivo: Nombre o ruta del archivo CSV
        
    Returns:
        DataFrame con los datos del CSV
        
    Raises:
        FileNotFoundError: Si el archivo no existe
        ValueError: Si no es un CSV válido
    """
    # Validar que el archivo exista
    ruta = Path(nombre_archivo)
    
    if not ruta.exists():
        raise FileNotFoundError(f"❌ El archivo '{nombre_archivo}' no existe")
    
    if not ruta.is_file():
        raise ValueError(f"❌ '{nombre_archivo}' no es un archivo válido")
    
    if ruta.suffix.lower() != '.csv':
        raise ValueError(f"❌ El archivo debe ser .csv, se recibió '{ruta.suffix}'")
    
    # Leer el CSV
    try:
        df = pd.read_csv(nombre_archivo)
        return df
    except pd.errors.EmptyDataError:
        raise ValueError("❌ El archivo CSV está vacío")
    except Exception as e:
        raise ValueError(f"❌ Error al leer el CSV: {e}")


def validar_estructura(df):
    """
    Valida que el DataFrame tenga la estructura esperada.
    
    Args:
        df: DataFrame a validar
        
    Raises:
        ValueError: Si falta alguna columna requerida o está vacío
    """
    columnas_requeridas = {"fecha", "descripcion", "monto"}
    columnas_presentes = set(df.columns)
    
    if not columnas_requeridas.issubset(columnas_presentes):
        faltantes = columnas_requeridas - columnas_presentes
        raise ValueError(f"❌ Columnas faltantes: {', '.join(faltantes)}")
    
    if df.empty:
        raise ValueError("❌ El CSV no contiene datos (solo encabezados)")


def calcular_balance(df):
    """
    Calcula el balance total, validando los montos.
    
    Args:
        df: DataFrame con los datos
        
    Returns:
        float: Balance total calculado
        
    Raises:
        ValueError: Si hay errores en la conversión de montos
    """
    try:
        # Convertir monto a numérico
        df["monto"] = pd.to_numeric(df["monto"], errors="coerce")
        
        # Verificar conversiones fallidas
        if df["monto"].isna().any():
            filas_invalidas = df[df["monto"].isna()].index.tolist()
            raise ValueError(f"❌ Montos inválidos en filas: {filas_invalidas}")
        
        total = df["monto"].sum()
        return total
    except pd.errors.InvalidOperation as e:
        raise ValueError(f"❌ Error en operación con números: {e}")


def mostrar_resultados(df, total):
    """Muestra los resultados de forma formateada."""
    print("\n" + "=" * 70)
    print("RESUMEN DE TRANSACCIONES")
    print("=" * 70)
    print("\nTransacciones:")
    print(df.to_string(index=False))
    print("\n" + "=" * 70)
    print(f"Balance total: ${total:,.0f}")
    print("=" * 70 + "\n")


def main():
    """Función principal con manejo completo de errores."""
    try:
        # Cargar configuración desde .env
        print("⚙️  Cargando configuración...")
        nombre_archivo, debug_mode = cargar_configuracion()
        
        # Si no hay archivo en .env, solicitar al usuario
        if not nombre_archivo:
            nombre_archivo = input("Ingrese nombre del archivo CSV: ").strip()
        
        if not nombre_archivo:
            print("❌ El nombre del archivo no puede estar vacío")
            return
        
        if debug_mode:
            print(f"🔧 DEBUG: Archivo = {nombre_archivo}")
        
        # Validar y leer el CSV
        print(f"📂 Leyendo archivo '{nombre_archivo}'...")
        df = validar_y_leer_csv(nombre_archivo)
        print(f"✓ Archivo leído correctamente ({len(df)} registros)")
        
        # Validar estructura
        print("🔍 Validando estructura del CSV...")
        validar_estructura(df)
        print("✓ Estructura válida")
        
        # Calcular balance
        print("🧮 Calculando balance...")
        total = calcular_balance(df)
        print("✓ Balance calculado")
        
        # Mostrar resultados
        mostrar_resultados(df, total)
        
    except FileNotFoundError as e:
        print(f"\n{e}")
    except ValueError as e:
        print(f"\n{e}")
    except KeyboardInterrupt:
        print("\n\n⚠️ Operación cancelada por el usuario")
    except Exception as e:
        print(f"\n❌ Error inesperado: {e}")


if __name__ == "__main__":
    main()