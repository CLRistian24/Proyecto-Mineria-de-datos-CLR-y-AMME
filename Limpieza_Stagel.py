import pandas as pd
import numpy as np

def limpiar_csv(nombre_archivo):
    try:
        # Cargar el archivo CSV con separador ';'
        df = pd.read_csv(nombre_archivo, sep=';')
        print(f"Archivo '{nombre_archivo}' cargado exitosamente.")
        print("Dimensiones iniciales del DataFrame:", df.shape)
        print("\nValores nulos iniciales por columna:")
        print(df.isnull().sum())

        # Limpiar valores NaN generales
        for columna in df.columns:
            if df[columna].isnull().any():
                if pd.api.types.is_numeric_dtype(df[columna]):
                    # Rellenar NaN en columnas numéricas con la media
                    media = df[columna].mean()
                    df[columna].fillna(media, inplace=True)
                    print(f"  - Columna '{columna}': NaN rellenados con la media ({media:.2f}).")
                else:
                    # Rellenar NaN en columnas de texto con la moda
                    if not df[columna].mode().empty:
                        moda = df[columna].mode()[0]
                        df[columna].fillna(moda, inplace=True)
                        print(f"  - Columna '{columna}': NaN rellenados con la moda ('{moda}').")
                    else:
                        df[columna].fillna('Desconocido', inplace=True)
                        print(f"  - Columna '{columna}': NaN rellenados con 'Desconocido' (moda no disponible).")

        # Limpiar cadenas de texto defectuosas 
        columnas_string = ['mode', 'payment', 'parking_type', 'bus_route', 'boarding_station', 'arrival_station']
        for columna in columnas_string:
            if columna in df.columns:
                # Convertir a string si no lo es
                df[columna] = df[columna].astype(str)
                
                # Reemplazar valores defectuosos comunes en este dataset 
                df[columna] = df[columna].replace(['not applicable', 'Other', '', ';;', 'nan', np.nan], pd.NA)
                
                # Eliminar espacios en blanco al inicio y al final
                df[columna] = df[columna].str.strip()
                
                # Reemplazar múltiples espacios por uno solo
                df[columna] = df[columna].str.replace(r'\s+', ' ', regex=True)
                
                # Traducir valores de inglés a español (diccionarios específicos por columna)
                if columna == 'mode':
                    # Traducciones para modos de transporte
                    traducciones_mode = {
                        'car - as driver': 'coche - como conductor',
                        'car - as passenger': 'coche - como pasajero',
                        'bus': 'autobús',
                        'walk': 'caminata',
                        'subway': 'metro',
                        'school bus': 'autobús escolar',
                        'motorcycle - as driver': 'motocicleta - como conductor',
                        'bicycle': 'bicicleta',
                        'other': 'otro',
                        'private charter': 'fletamento privado'
                    }
                    df[columna] = df[columna].replace(traducciones_mode)
                    print(f"  - Columna '{columna}': Modos de transporte traducidos al español.")
                
                if columna == 'payment':
                    # Traducciones para métodos de pago
                    traducciones_payment = {
                        'cash': 'efectivo',
                        'student transit card': 'tarjeta de tránsito estudiantil',
                        'worker transit voucher': 'vale de tránsito laboral',
                        'standard transit card': 'tarjeta de tránsito estándar',
                        'other': 'otro',
                        'subsidized by government': 'subvencionado por el gobierno'
                    }
                    df[columna] = df[columna].replace(traducciones_payment)
                    print(f"  - Columna '{columna}': Métodos de pago traducidos al español.")
                
                if columna == 'parking_type':
                    # Traducciones para tipos de estacionamiento
                    traducciones_parking = {
                        'on-street parking': 'estacionamiento en calle',
                        'own parking space': 'espacio de estacionamiento propio',
                        'public parking lot': 'estacionamiento público',
                        'did not park': 'no estacionó',
                        'private parking lot (paid hourly)': 'estacionamiento privado (pago por hora)',
                        'private parking lot (paid monthly)': 'estacionamiento privado (pago mensual)'
                    }
                    df[columna] = df[columna].replace(traducciones_parking)
                    print(f"  - Columna '{columna}': Tipos de estacionamiento traducidos al español.")
                
                if columna == 'bus_route':
                    df[columna] = df[columna].replace('', 'Desconocido')
                    print(f"  - Columna '{columna}': Rutas de bus limpiadas (vacíos a 'Desconocido').")
                
                if columna in ['boarding_station', 'arrival_station']:
                    df[columna] = df[columna].str.replace(r'\s*\(Metrô\)', '', regex=True).str.strip()
                    # Traducciones simples si hay términos en inglés 
                    traducciones_estaciones = {
                        'Central': 'Central',
                        'Samambaia': 'Samambaia',
                       
                    }
                    df[columna] = df[columna].replace(traducciones_estaciones)
                    print(f"  - Columna '{columna}': Estaciones limpiadas y traducidas (si aplica).")
                df[columna] = df[columna].fillna(df[columna].mode()[0] if not df[columna].mode().empty else 'Desconocido')
                print(f"  - Columna '{columna}': NaN restantes rellenados con moda post-traducción.")

        # Verificar columnas numéricas específicas 
        columnas_numericas = ['stage_id', 'household_id', 'person_id', 'trip_id', 'stage_cost']
        for columna in columnas_numericas:
            if columna in df.columns:
                df[columna] = pd.to_numeric(df[columna], errors='coerce')
                if df[columna].isnull().any():
                    media = df[columna].mean()
                    df[columna].fillna(media, inplace=True)
                    print(f"  - Columna '{columna}': Convertida a numérica y NaN rellenados con media ({media:.2f}).")

        print("\nValores nulos después de la limpieza y traducción:")
        print(df.isnull().sum())
        print("\nPrimeras 5 filas del DataFrame limpio y traducido:")
        print(df.head())

        return df

    except FileNotFoundError:
        print(f"Error: El archivo '{nombre_archivo}' no fue encontrado.")
        return None
    except Exception as e:
        print(f"Ocurrió un error durante la limpieza: {e}")
        return None

# Implementacion principal
if __name__ == "__main__":
    nombre_archivo_entrada = "Stagel.csv"  # Cambia por la ruta a tu archivo (e.g., "MultipleFiles/Stagel.csv")
    nombre_archivo_salida = "Stagel_limpio_traducido.csv"

    df_limpio = limpiar_csv(nombre_archivo_entrada)

    if df_limpio is not None:
        # Guardar el DataFrame limpio y traducido en un nuevo archivo CSV (mismo separador ';')
        df_limpio.to_csv(nombre_archivo_salida, sep=';', index=False)
        print(f"\nDataFrame limpio y traducido guardado en '{nombre_archivo_salida}'")
        
        # Mostrar estadísticas finales
        print(f"Dimensiones finales del DataFrame: {df_limpio.shape}")
        print("Estadísticas descriptivas de columnas numéricas:")
        print(df_limpio.describe())
