import csv
import mysql.connector
from mysql.connector import Error
import decimal

# Establece una conexión a la base de datos MySQL.
def connect_to_database(config):
    try:
        conn = mysql.connector.connect(**config)
        if conn.is_connected():
            print("Conexión a la base de datos exitosa.")
            return conn
    except Error as e:
        print(f"Error al conectar a la base de datos: {e}")
        return None
    
# Inserta datos en una tabla de dimensión o recupera la clave si ya existe.
def insert_into_dim(cursor, table_name, columns, values, unique_columns=None):

    if unique_columns:
        where_clauses = []
        select_values = []
        for col in unique_columns:
            where_clauses.append(f"{col} = %s")
            select_values.append(values[columns.index(col)])

        if where_clauses:
        
            clave_prefix = table_name.replace('Dim', 'Clave')
            select_sql = f"SELECT {clave_prefix} FROM {table_name} WHERE {' AND '.join(where_clauses)}"
            cursor.execute(select_sql, select_values)
            result = cursor.fetchone()
            if result:
                return result[0]

    insert_sql = f"INSERT INTO {table_name} ({', '.join(columns)}) VALUES ({', '.join(['%s'] * len(columns))})"
    try:
        cursor.execute(insert_sql, values)
        return cursor.lastrowid
    except Error as e:
        if e.errno == 1062: 
            print(f"Advertencia: Entrada duplicada para {table_name} con valores {values}. Recuperando clave existente.")
            if unique_columns:
                where_clauses = [f"{col} = %s" for col in unique_columns]
                select_values = [values[columns.index(col)] for col in unique_columns]
                clave_prefix = table_name.replace('Dim', 'Clave')
                select_sql = f"SELECT {clave_prefix} FROM {table_name} WHERE {' AND '.join(where_clauses)}"
                cursor.execute(select_sql, select_values)
                result = cursor.fetchone()
                if result:
                    return result[0]
        raise e

# Crea un registro por defecto en una dimensión si no existe, y retorna su clave.
def get_or_create_default_dim(cursor, table_name, default_values, unique_columns):
    clave_prefix = table_name.replace('Dim', 'Clave')
    where_clauses = [f"{col} = %s" for col in unique_columns]
    select_sql = f"SELECT {clave_prefix} FROM {table_name} WHERE {' AND '.join(where_clauses)}"
    cursor.execute(select_sql, default_values)
    result = cursor.fetchone()
    if result:
        return result[0]
    
    # Si no existe, insertar el valor por defecto
    insert_sql = f"INSERT INTO {table_name} ({', '.join(unique_columns)}) VALUES ({', '.join(['%s'] * len(unique_columns))})"
    cursor.execute(insert_sql, default_values)
    return cursor.lastrowid

# Carga datos desde el archivo CSV 
def load_data_from_csv(file_path, conn):

    cursor = conn.cursor()

    insert_fact_sql = """
    INSERT INTO FactGastoHogar (
        ClaveHogar, ClaveUbicacion, ClaveTiempo, ClaveIngreso, ClaveTenencia,
        ClaveTipoVivienda, ClaveInfraestructura, ClaveServicio, ClaveTrabajadorDomestico,
        MontoGasto
    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """

    # Crear registros por defecto para dimensiones sin datos directos del CSV

    default_ubicacion = get_or_create_default_dim(cursor, "DimUbicacion", ["Desconocido", "Desconocido"], ["Macrozona", "RegionAdministrativa"])
    default_tiempo = get_or_create_default_dim(cursor, "DimTiempo", ["N/A"], ["AñoVehiculoMasNuevo"])
    default_ingreso = get_or_create_default_dim(cursor, "DimIngreso", ["Desconocido"], ["RangoIngreso"])
    default_tenencia = get_or_create_default_dim(cursor, "DimTenencia", ["Desconocido"], ["TenenciaHogar"])
    default_tipo_vivienda = get_or_create_default_dim(cursor, "DimTipoVivienda", ["Desconocido"], ["TipoVivienda"])
    default_infraestructura = get_or_create_default_dim(cursor, "DimInfraestructura", ["Desconocido", "Desconocido", "Desconocido"], ["SuministroAguaTuberia", "PavimentoCalle", "EspacioEstacionamientoPrivado"])
    default_servicio = get_or_create_default_dim(cursor, "DimServicio", ["Desconocido", "Desconocido"], ["TVCable", "AsistenciaSocial"])
    default_trabajador = get_or_create_default_dim(cursor, "DimTrabajadorDomestico", ["Desconocido"], ["EstadoTrabajadorDomestico"])

    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f, delimiter=';')
            for i, row in enumerate(reader):
                expf_trip_str = row.get('expf_trip', '0.00')
                try:
                    expf_trip_decimal = decimal.Decimal(expf_trip_str)
                    monto_gasto = expf_trip_decimal.quantize(decimal.Decimal('0.00'), rounding=decimal.ROUND_HALF_UP)
                except (ValueError, decimal.InvalidOperation):
                    monto_gasto = decimal.Decimal('0.00')
                    
                clave_hogar = insert_into_dim(
                    cursor,
                    "DimHogar",
                    ["IDHogar", "PersonasEnHogar", "Banos", "Habitaciones", "Vehiculos", "Bicicletas", "Motocicletas"],
                    [
                        row.get('household_id'),  # Mapeo directo a IDHogar
                        None,  # PersonasEnHogar (no disponible directamente, usar NULL)
                        None,  # Banos
                        None,  # Habitaciones
                        None,  # Vehiculos
                        None,  # Bicicletas
                        None   # Motocicletas
                    ],
                    unique_columns=["IDHogar"]
                )

                cursor.execute(insert_fact_sql, (
                    clave_hogar, default_ubicacion, default_tiempo, default_ingreso, default_tenencia,
                    default_tipo_vivienda, default_infraestructura, default_servicio, default_trabajador,
                    monto_gasto
                ))

                if (i + 1) % 100 == 0:
                    conn.commit()
                    print(f"Se han procesado {i + 1} filas.")

        conn.commit()
        print("Todos los datos han sido cargados exitosamente.")
    except FileNotFoundError:
        print(f"Error: El archivo CSV no se encontró en la ruta: {file_path}")
    except Exception as e:
        conn.rollback()
        print(f"Error durante la carga de datos: {e}")
    finally:
        cursor.close()

def main():
    config = {
        'user': 'root',
        'password': 'CR!57!4nLR(',
        'host': 'localhost',
        'database': 'BaseDatosHogares',
        'raise_on_warnings': True
    }

    # Ruta al CSV de trips 
    csv_file_path = 'Archivos reducidos/Trip1_limpio_traducido.csv'

    conn = connect_to_database(config)
    if conn:
        try:
            load_data_from_csv(csv_file_path, conn)
        finally:
            conn.close()
            print("Conexión a la base de datos cerrada.")

if __name__ == "__main__":
    main()