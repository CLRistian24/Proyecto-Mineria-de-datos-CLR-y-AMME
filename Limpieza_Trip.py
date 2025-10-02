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

        # Definir columnas numéricas y de string 
        columnas_numericas = [
            'trip_id', 'household_id', 'person_id', 'tz_origin', 'tz_destination',
            'trip_less_than_500m', 'includes_walk', 'includes_bicycle', 'includes_subway',
            'includes_brt', 'includes_bus', 'includes_unlicensed_service',
            'includes_private_charter', 'includes_school_bus', 'includes_car_as_driver',
            'includes_car_as_passenger', 'includes_motorcycle_as_driver',
            'includes_motorcycle_as_passenger', 'includes_taxi', 'includes_motorbicycle_taxi',
            'includes_private_driver', 'includes_other_modes',
            'includes_active_transportation', 'includes_individual_transportation',
            'includes_collective_transportation', 'active_transport_walk',
            'active_transport_bicycle', 'collective_public_transport',
            'collective_private_transport', 'individual_private_transport',
            'individual_public_transport', 'other_modes', 'expf_trip', 'expf_trip_adjusted'
        ]
        columnas_string = [
            'ar_origin', 'ar_destination', 'mode_category', 'mode_type',
            'activity_origin', 'activity_destination', 'activity_origin_companion',
            'activity_destination_companion', 'trip_activity', 'trip_activity_category',
            'trip_activity_consolidated', 'trip_activity_consolidated_category'
        ]
        columnas_tiempo = ['origin_time', 'destination_time', 'trip_duration']

        # Limpiar valores NaN
        for columna in df.columns:
            if df[columna].isnull().any():
                if columna in columnas_numericas:
                    # Rellenar NaN en columnas numéricas con la media
                    media = df[columna].mean()
                    df[columna].fillna(media, inplace=True)
                    print(f"  - Columna '{columna}': NaN rellenados con la media ({media:.2f}).")
                elif columna in columnas_string:
                    # Rellenar NaN en columnas de texto con la moda
                    if not df[columna].mode().empty:
                        moda = df[columna].mode()[0]
                        df[columna].fillna(moda, inplace=True)
                        print(f"  - Columna '{columna}': NaN rellenados con la moda ('{moda}').")
                    else:
                        df[columna].fillna('Desconocido', inplace=True)
                        print(f"  - Columna '{columna}': NaN rellenados con 'Desconocido' (moda no disponible).")
                elif columna in columnas_tiempo:
                    # Para columnas de tiempo, rellenar con la moda si son strings o con un valor predeterminado
                    if df[columna].dtype == 'object':
                        if not df[columna].mode().empty:
                            moda = df[columna].mode()[0]
                            df[columna].fillna(moda, inplace=True)
                            print(f"  - Columna '{columna}': NaN rellenados con la moda ('{moda}').")
                        else:
                            df[columna].fillna('00:00:00', inplace=True) # Valor predeterminado para tiempo
                            print(f"  - Columna '{columna}': NaN rellenados con '00:00:00' (moda no disponible).")
                   
        # Limpiar cadenas de texto defectuosas y traducir
        for columna in columnas_string:
            if columna in df.columns:
                # Convertir a string si no lo es
                df[columna] = df[columna].astype(str)
                
                # Reemplazar valores defectuosos comunes
                df[columna] = df[columna].replace(['not applicable', 'Not applicable', 'Other', 'other', '', ';;', 'nan', np.nan], pd.NA)
                
                # Eliminar espacios en blanco
                df[columna] = df[columna].str.strip()
                
                # Reemplazar múltiples espacios por uno solo
                df[columna] = df[columna].str.replace(r'\s+', ' ', regex=True)

                # Traducir valores de inglés a español 
                traducciones_generales = {
                    'Home': 'Casa',
                    'Shop': 'Tienda',
                    'Main workplace': 'Lugar de trabajo principal',
                    'Main study place': 'Lugar de estudio principal',
                    'Taking someone somewhere': 'Llevar a alguien a algún lugar',
                    'Personal matters': 'Asuntos personales',
                    'Eating out': 'Comer fuera',
                    'Health': 'Salud',
                    'Business': 'Negocio',
                    'Secondary study place': 'Lugar de estudio secundario',
                    'Secondary workplace': 'Lugar de trabajo secundario',
                    'Leisure': 'Ocio',
                    'Other': 'Otro', 
                    'Work': 'Trabajo',
                    'Study': 'Estudio'
                }
                df[columna] = df[columna].replace(traducciones_generales)

                if columna == 'mode_category':
                    traducciones_mode_category = {
                        'IT': 'Transporte Individual',
                        'CT': 'Transporte Colectivo',
                        'AM': 'Modo Activo'
                    }
                    df[columna] = df[columna].replace(traducciones_mode_category)
                    print(f"  - Columna '{columna}': Categorías de modo traducidas al español.")
                
                if columna == 'mode_type':
                    traducciones_mode_type = {
                        'IT_private': 'Individual Privado',
                        'CT_public': 'Colectivo Público',
                        'AM_walk': 'Activo - Caminar',
                        'CT_private': 'Colectivo Privado',
                        'AM_bicycle': 'Activo - Bicicleta',
                        'Other': 'Otro' 
                    }
                    df[columna] = df[columna].replace(traducciones_mode_type)
                    print(f"  - Columna '{columna}': Tipos de modo traducidos al español.")

                df[columna] = df[columna].astype(str)
                df[columna] = df[columna].fillna(df[columna].mode()[0] if not df[columna].mode().empty else 'Desconocido')
                print(f"  - Columna '{columna}': NaN restantes rellenados con moda post-traducción.")

        # Asegurar que las columnas de tiempo estén en formato de tiempo
        for col_tiempo in columnas_tiempo:
            if col_tiempo in df.columns:
               
                df[col_tiempo] = pd.to_datetime(df[col_tiempo], format='%H:%M:%S', errors='coerce').dt.time
                # Si quedan NaT , rellenar con un valor predeterminado 
                if df[col_tiempo].isnull().any():
                    df[col_tiempo].fillna(pd.to_datetime('00:00:00').time(), inplace=True)
                    print(f"  - Columna '{col_tiempo}': Convertida a formato de tiempo y NaT rellenados con '00:00:00'.")

        # Verificar columnas numéricas y asegurar que sean del tipo correcto
        for columna in columnas_numericas:
            if columna in df.columns:
                df[columna] = pd.to_numeric(df[columna], errors='coerce')
                if df[columna].isnull().any():
                    media = df[columna].mean()
                    df[columna].fillna(media, inplace=True)
                    print(f"  - Columna '{columna}': Convertida a numérica y NaN rellenados con media ({media:.2f}).")
               
                if df[columna].dtype == 'float64' and df[columna].apply(lambda x: x.is_integer() if pd.notna(x) else True).all():
                    df[columna] = df[columna].astype('Int64') 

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

# Implementacion
if __name__ == "__main__":
    nombre_archivo_entrada = "Trip1.csv"  
    nombre_archivo_salida = "Trip1_limpio_traducido.csv"

    df_limpio = limpiar_csv(nombre_archivo_entrada)

    if df_limpio is not None:
        # Guardar el DataFrame limpio y traducido en un nuevo archivo CSV (mismo separador ';')
        df_limpio.to_csv(nombre_archivo_salida, sep=';', index=False)
        print(f"\nDataFrame limpio y traducido guardado en '{nombre_archivo_salida}'")
        
        print(f"Dimensiones finales del DataFrame: {df_limpio.shape}")
        print("Estadísticas descriptivas de columnas numéricas:")
        print(df_limpio.describe())
