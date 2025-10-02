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

        #  Limpiar cadenas de texto defectuosas 
        columnas_string = ['age', 'gender', 'education_level', 'area_of_occupation', 
                          'has_driver_license', 'is_disabled', 'sector_if_private_worker', 
                          'sector_if_civil_servant']
        for columna in columnas_string:
            if columna in df.columns and pd.api.types.is_string_dtype(df[columna]):
                # Reemplazar valores defectuosos comunes en este dataset 
                df[columna] = df[columna].replace(['Not applicable', 'Other', '', ';;', np.nan], pd.NA)
                
                # Eliminar espacios en blanco al inicio y al final
                df[columna] = df[columna].str.strip()
                
                # Reemplazar múltiples espacios por uno solo
                df[columna] = df[columna].str.replace(r'\s+', ' ', regex=True)
                
                #  Traducir valores de inglés a español 
                if columna == 'age':
                    traducciones_age = {
                        '60 to 69 years old': '60 a 69 años',
                        '50 to 59 years old': '50 a 59 años',
                        '40 to 49 years old': '40 a 49 años',
                        '18 to 19 years old': '18 a 19 años',
                        '10 to 14 years old': '10 a 14 años',
                        '30 to 39 years old': '30 a 39 años',
                        '25 to 29 years old': '25 a 29 años',
                        '20 to 24 years old': '20 a 24 años',
                        '70 to 79 years old': '70 a 79 años',
                        '15 to 17 years old': '15 a 17 años',
                        '5 to 9 years old': '5 a 9 años',
                        '0 to 4 years old': '0 a 4 años',
                        'More than 80 years old': 'Más de 80 años',
                        'Younger than 6 years old / not student': 'Menor de 6 años / no estudiante'
                    }
                    df[columna] = df[columna].replace(traducciones_age)
                    print(f"  - Columna '{columna}': Rangos de edad traducidos al español.")
                
                if columna == 'gender':
                    traducciones_gender = {
                        'Male': 'Masculino',
                        'Female': 'Femenino'
                    }
                    df[columna] = df[columna].replace(traducciones_gender)
                    print(f"  - Columna '{columna}': Géneros traducidos al español.")
                
                if columna == 'education_level':
                    traducciones_education = {
                        'Incomplete lower-secondary/middle school': 'Secundaria incompleta',
                        'Complete upper-secondary/high school': 'Secundaria completa',
                        'Incomplete undergraduate school': 'Universidad incompleta',
                        'Complete undergraduate school': 'Universidad completa',
                        'Complete graduate school': 'Posgrado completo',
                        'Complete lower-secondary/middle school': 'Secundaria completa (básica)',
                        'Incomplete upper-secondary/high school': 'Secundaria incompleta (avanzada)',
                        'Early childhood/kindergarden level': 'Educación inicial',
                        'Illiterate': 'Analfabeto',
                        'Literate, but with no education level': 'Alfabetizado sin nivel formal'
                    }
                    df[columna] = df[columna].replace(traducciones_education)
                    print(f"  - Columna '{columna}': Niveles educativos traducidos al español.")
                
                if columna == 'area_of_occupation':
                    traducciones_occupation = {
                        'Retired': 'Jubilado',
                        'Self-employed (professional)': 'Autónomo (profesional)',
                        'Other': 'Otro',
                        'Homekeeper': 'Ama de casa',
                        'Businessperson': 'Empresario',
                        'Private worker': 'Trabajador privado',
                        'Student (regular courses)': 'Estudiante (cursos regulares)',
                        'Civil servent': 'Funcionario público',
                        'Unemployed': 'Desempleado',
                        'Student (extension courses)': 'Estudiante (cursos de extensión)',
                        'No activity': 'Sin actividad',
                        'Domestic worker': 'Trabajador doméstico',
                        'Self-employed (casual)': 'Autónomo (ocasional)'
                    }
                    df[columna] = df[columna].replace(traducciones_occupation)
                    print(f"  - Columna '{columna}': Áreas de ocupación traducidas al español.")
                
                if columna == 'has_driver_license':
                    traducciones_license = {
                        'Yes': 'Sí',
                        'No': 'No'
                    }
                    df[columna] = df[columna].replace(traducciones_license)
                    print(f"  - Columna '{columna}': Licencia de conducir traducida al español.")
                
                if columna == 'is_disabled':
                    traducciones_disabled = {
                        'Not disabled': 'No discapacitado',
                        'Other impairments': 'Otras discapacidades',
                        'Partial or Total Blindness': 'Ceguera parcial o total',
                        'Permanent physical difficulty to walk or to climb stairs': 'Dificultad física permanente para caminar o subir escaleras',
                        'Temporary physical difficulty to walk or to climb stairs': 'Dificultad física temporal para caminar o subir escaleras',
                        'Uses wheelchair': 'Usa silla de ruedas',
                        'Cognitive impairment': 'Discapacidad cognitiva'
                    }
                    df[columna] = df[columna].replace(traducciones_disabled)
                    print(f"  - Columna '{columna}': Discapacidades traducidas al español.")
                
                if columna == 'sector_if_private_worker':
                    traducciones_sector_private = {
                        'Service': 'Servicios',
                        'Commerce': 'Comercio',
                        'Other sector': 'Otro sector',
                        'Finantial sector': 'Sector financiero',  
                        'Construction': 'Construcción',
                        'Industry': 'Industria'
                    }
                    df[columna] = df[columna].replace(traducciones_sector_private)
                    print(f"  - Columna '{columna}': Sectores privados traducidos al español.")
                
                if columna == 'sector_if_civil_servant':
                    traducciones_sector_civil = {
                        'Federal Civil Service': 'Servicio Civil Federal',
                        'Local Civil Service': 'Servicio Civil Local'
                    }
                    df[columna] = df[columna].replace(traducciones_sector_civil)
                    print(f"  - Columna '{columna}': Sectores civiles traducidos al español.")

              
                    if not df[columna].mode().empty:
                        moda = df[columna].mode()[0]
                        df[columna].fillna(moda, inplace=True)
                        print(f"  - Columna '{columna}': NaN restantes rellenados con moda post-traducción ('{moda}').")

        # Verificar columnas numéricas específicas si necesitan conversión
        columnas_numericas = ['person_id', 'household_id', 'expf_person']
        for columna in columnas_numericas:
            if columna in df.columns:

                df[columna] = pd.to_numeric(df[columna], errors='coerce')
                # Rellenar cualquier NaN resultante con media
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
    nombre_archivo_entrada = "Personl.csv" 
    nombre_archivo_salida = "Personl_limpio_traducido.csv"

    df_limpio = limpiar_csv(nombre_archivo_entrada)

    if df_limpio is not None:
        df_limpio.to_csv(nombre_archivo_salida, sep=';', index=False)
        print(f"\nDataFrame limpio y traducido guardado en '{nombre_archivo_salida}'")
        
        print(f"Dimensiones finales del DataFrame: {df_limpio.shape}")
        print("Estadísticas descriptivas de columnas numéricas:")
        print(df_limpio.describe())
