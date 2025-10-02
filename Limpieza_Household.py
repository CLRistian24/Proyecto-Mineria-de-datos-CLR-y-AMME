import pandas as pd
import numpy as np

def limpiar_archivo_csv(ruta_archivo):
    try:
        # Cargar el archivo CSV
        marco_datos = pd.read_csv(ruta_archivo, sep=';')
        print(f"Archivo '{ruta_archivo}' cargado exitosamente.")
        print("Dimensiones iniciales del DataFrame:", marco_datos.shape)
        print("\nValores nulos iniciales por columna:")
        print(marco_datos.isnull().sum())

        # 1. Limpiar valores NaN
        for nombre_columna in marco_datos.columns:
            if marco_datos[nombre_columna].isnull().any():
                if pd.api.types.is_numeric_dtype(marco_datos[nombre_columna]):
                    # Rellenar NaN en columnas numéricas con la media
                    valor_media = marco_datos[nombre_columna].mean()
                    marco_datos[nombre_columna].fillna(valor_media, inplace=True)
                    print(f"  - Columna '{nombre_columna}': NaN rellenados con la media ({valor_media:.2f}).")
                else:
                    # Rellenar NaN en columnas de texto con la moda
                    if not marco_datos[nombre_columna].mode().empty:
                        valor_moda = marco_datos[nombre_columna].mode()[0]
                        marco_datos[nombre_columna].fillna(valor_moda, inplace=True)
                        print(f"  - Columna '{nombre_columna}': NaN rellenados con la moda ('{valor_moda}').")
                    else:
                        marco_datos[nombre_columna].fillna('Desconocido', inplace=True)
                        print(f"  - Columna '{nombre_columna}': NaN rellenados con 'Desconocido' (moda no disponible).")

        # Limpiar cadenas de texto defectuosas
        # Esto es un ejemplo, puedes añadir más reglas de limpieza según tus datos
        for nombre_columna in marco_datos.columns:
            if pd.api.types.is_string_dtype(marco_datos[nombre_columna]):
                # Eliminar espacios en blanco al inicio y al final
                marco_datos[nombre_columna] = marco_datos[nombre_columna].str.strip()
                # Reemplazar dobles espacios por uno solo
                marco_datos[nombre_columna] = marco_datos[nombre_columna].str.replace(r'\s+', ' ', regex=True)

                if nombre_columna == 'income':
        
                    def procesar_ingresos(valor):
                        if isinstance(valor, str):
                            valor = valor.replace('R$', '').replace(',', '').strip()
                            if 'More than' in valor and 'less than' in valor:
                                # Extraer los números y calcular un promedio o tomar el límite inferior
                                partes = valor.split('and')
                                if len(partes) == 2:
                                    try:
                                        limite_inferior = float(partes[0].replace('More than', '').strip())
                                        limite_superior = float(partes[1].replace('less than', '').strip())
                                        return (limite_inferior + limite_superior) / 2
                                    except ValueError:
                                        return np.nan
                                else:
                                    return np.nan
                            elif 'More than' in valor:
                                try:
                                    return float(valor.replace('More than', '').strip())
                                except ValueError:
                                    return np.nan
                            elif 'Has no income' in valor:
                                return 0.0 # Asignar 0 a 'Has no income'
                            else:
                                try:
                                    return float(valor)
                                except ValueError:
                                    return np.nan
                        return valor
                    marco_datos[nombre_columna] = marco_datos[nombre_columna].apply(procesar_ingresos)
                
                    if marco_datos[nombre_columna].isnull().any():
                        media_ingresos = marco_datos[nombre_columna].mean()
                        marco_datos[nombre_columna].fillna(media_ingresos, inplace=True)
                        print(f"  - Columna '{nombre_columna}': Valores numéricos de ingresos limpiados y NaN rellenados con la media ({media_ingresos:.2f}).")

        
                if nombre_columna == 'year_of_newest_vehicle':
                    def procesar_ano(valor):
                        if isinstance(valor, str):
                            valor = valor.strip().lower()
                            if 'not applicable' in valor:
                                return np.nan 
                            elif 'or newer' in valor:
                                return 2014 
                            elif 'to' in valor:
                                try:
                                    ano_inicio, ano_fin = map(int, valor.split('to'))
                                    return (ano_inicio + ano_fin) / 2
                                except ValueError:
                                    return np.nan
                            else:
                                try:
                                    return float(valor)
                                except ValueError:
                                    return np.nan
                        return valor
                    marco_datos[nombre_columna] = marco_datos[nombre_columna].apply(procesar_ano)
                    if marco_datos[nombre_columna].isnull().any():
                        media_ano = marco_datos[nombre_columna].mean()
                        marco_datos[nombre_columna].fillna(media_ano, inplace=True)
                        print(f"  - Columna '{nombre_columna}': Valores de año limpiados y NaN rellenados con la media ({media_ano:.0f}).")
                        
                if nombre_columna == 'domestic_worker':
                    marco_datos[nombre_columna] = marco_datos[nombre_columna].replace({
                        'No domestic workers': 'No',
                        'Yes, occasional': 'Sí, ocasional',
                        'Yes, regular': 'Sí, regular',
                        'Yes, living-in': 'Sí, interna'
                    })
                    print(f"  - Columna '{nombre_columna}': Valores estandarizados.")

                if nombre_columna == 'household_tenure':
                    marco_datos[nombre_columna] = marco_datos[nombre_columna].replace({
                        'Owned': 'Propiedad',
                        'Rented': 'Alquilado',
                        'Living as a guest': 'Huésped',
                        'In process of owning': 'En proceso de compra',
                        'Other type': 'Otro'
                    })
                    print(f"  - Columna '{nombre_columna}': Valores estandarizados.")

                if nombre_columna == 'piped_water_supply':
                    marco_datos[nombre_columna] = marco_datos[nombre_columna].replace({
                        'Yes, available at least in one room': 'Sí',
                        'Yes, but only connected to a tap outside of the house (in the property)': 'Sí (grifo exterior)',
                        'No': 'No'
                    })
                    print(f"  - Columna '{nombre_columna}': Valores estandarizados.")
                    
                if nombre_columna == 'street_pavement':
                    marco_datos[nombre_columna] = marco_datos[nombre_columna].replace({
                        'Asphalt, concrete': 'Asfalto/Concreto',
                        'Gravel surface': 'Grava'
                    })
                    print(f"  - Columna '{nombre_columna}': Valores estandarizados.")

                if nombre_columna == 'private_parking_space':
                    marco_datos[nombre_columna] = marco_datos[nombre_columna].replace({
                        'Available': 'Sí',
                        'Not available': 'No'
                    })
                    print(f"  - Columna '{nombre_columna}': Valores estandarizados.")

                if nombre_columna in ['cable_tv', 'social_assistence']:
                    marco_datos[nombre_columna] = marco_datos[nombre_columna].replace({
                        'Available': 'Sí',
                        'Not available': 'No'
                    })
                    print(f"  - Columna '{nombre_columna}': Valores estandarizados.")

                if nombre_columna == 'dwelling_type':
                    marco_datos[nombre_columna] = marco_datos[nombre_columna].replace({
                        'Brickwork house': 'Casa de mampostería',
                        'Apartment': 'Apartamento',
                        'Unfinished brickwork': 'Mampostería sin terminar',
                        'Shack (with floor finish)': 'Choza con acabado de piso',
                        'Shack (no floor finish)': 'Choza sin acabado de piso',
                        'Other': 'Otro'
                    })
                    print(f"  - Columna '{nombre_columna}': Valores estandarizados y traducidos.")

        print("\nValores nulos después de la limpieza:")
        print(marco_datos.isnull().sum())
        print("\nPrimeras 5 filas del DataFrame limpio:")
        print(marco_datos.head())

        return marco_datos

    except FileNotFoundError:
        print(f"Error: El archivo '{ruta_archivo}' no fue encontrado.")
        return None
    except Exception as e:
        print(f"Ocurrió un error durante la limpieza: {e}")
        return None

# Implementacion principal
if __name__ == "__main__":
    ruta_entrada = "Householdl.csv" 
    ruta_salida = "Householdl_limpio_traducido.csv" 

    marco_datos_limpio = limpiar_archivo_csv(ruta_entrada)

    if marco_datos_limpio is not None:
        marco_datos_limpio.to_csv(ruta_salida, sep=';', index=False)
        print(f"\nDataFrame limpio guardado en '{ruta_salida}'")
