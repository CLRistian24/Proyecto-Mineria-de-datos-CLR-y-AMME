import csv
import mysql.connector
from mysql.connector import Error
import decimal

def connect_to_database(config):
    try:
        conn = mysql.connector.connect(**config)
        if conn.is_connected():
            return conn
    except Error as e:
        print(f"Error al conectar a la base de datos: {e}")
        return None

def insert_into_dim(cursor, table_name, columns, values, unique_columns=None):
    if unique_columns:
        where_clauses = []
        for col in unique_columns:
            where_clauses.append(f"{col} = %s")
        if where_clauses:
            select_sql = f"SELECT {table_name.replace('Dim', 'Clave')} FROM {table_name} WHERE {' AND '.join(where_clauses)}"
            select_values = [values[columns.index(col)] for col in unique_columns]
            cursor.execute(select_sql, select_values)
            result = cursor.fetchone()
            if result:
                return result[0]

    insert_sql = f"INSERT INTO {table_name} ({', '.join(columns)}) VALUES ({', '.join(['%s'] * len(columns))})"
    cursor.execute(insert_sql, values)
    return cursor.lastrowid

def load_data_from_csv(file_path, conn):
    cursor = conn.cursor()

    insert_fact_sql = """
    INSERT INTO FactGastoHogar (
        ClaveHogar, ClaveUbicacion, ClaveTiempo, ClaveIngreso, ClaveTenencia,
        ClaveTipoVivienda, ClaveInfraestructura, ClaveServicio, ClaveTrabajadorDomestico,
        MontoGasto
    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """

    with open(file_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f, delimiter=';')
        for row in reader:
            # Formatear year_of_newest_vehicle para que no sea demasiado largo
            year_vehicle = row['year_of_newest_vehicle']
            # Truncar o redondear a 4 decimales si es decimal
            try:
                year_vehicle_decimal = decimal.Decimal(year_vehicle)
                year_vehicle_str = str(year_vehicle_decimal.quantize(decimal.Decimal('0.0001')))
            except (decimal.InvalidOperation, ValueError):
                year_vehicle_str = year_vehicle[:30]  # Truncar a 30 caracteres si no es decimal

            clave_hogar = insert_into_dim(
                cursor,
                "DimHogar",
                ["IDHogar", "PersonasEnHogar", "Banos", "Habitaciones", "Vehiculos", "Bicicletas", "Motocicletas"],
                [row['household_id'], row['people_in_household'], row['bathrooms'], row['bedrooms'], row['vehicles'], row['bicycles'], row['motorcycles']],
                unique_columns=["IDHogar"]
            )

            clave_ubicacion = insert_into_dim(
                cursor,
                "DimUbicacion",
                ["Macrozona", "RegionAdministrativa"],
                [row['macrozone'], row['administrative_region']],
                unique_columns=["Macrozona", "RegionAdministrativa"]
            )

            clave_tiempo = insert_into_dim(
                cursor,
                "DimTiempo",
                ["AñoVehiculoMasNuevo"],
                [year_vehicle_str],
                unique_columns=["AñoVehiculoMasNuevo"]
            )

            clave_ingreso = insert_into_dim(
                cursor,
                "DimIngreso",
                ["RangoIngreso"],
                [row['income']],
                unique_columns=["RangoIngreso"]
            )

            clave_tenencia = insert_into_dim(
                cursor,
                "DimTenencia",
                ["TenenciaHogar"],
                [row['household_tenure']],
                unique_columns=["TenenciaHogar"]
            )

            clave_tipo_vivienda = insert_into_dim(
                cursor,
                "DimTipoVivienda",
                ["TipoVivienda"],
                [row['dwelling_type']],
                unique_columns=["TipoVivienda"]
            )

            clave_infraestructura = insert_into_dim(
                cursor,
                "DimInfraestructura",
                ["SuministroAguaTuberia", "PavimentoCalle", "EspacioEstacionamientoPrivado"],
                [row['piped_water_supply'], row['street_pavement'], row['private_parking_space']],
                unique_columns=["SuministroAguaTuberia", "PavimentoCalle", "EspacioEstacionamientoPrivado"]
            )

            clave_servicio = insert_into_dim(
                cursor,
                "DimServicio",
                ["TVCable", "AsistenciaSocial"],
                [row['cable_tv'], row['social_assistence']],
                unique_columns=["TVCable", "AsistenciaSocial"]
            )

            clave_trabajador_domestico = insert_into_dim(
                cursor,
                "DimTrabajadorDomestico",
                ["EstadoTrabajadorDomestico"],
                [row['domestic_worker']],
                unique_columns=["EstadoTrabajadorDomestico"]
            )

            # Procesar monto gasto con control de errores y redondeo a 2 decimales
            monto_gasto_str = row['expf_household']
            try:
                monto_gasto_decimal = decimal.Decimal(monto_gasto_str)
                monto_gasto = monto_gasto_decimal.quantize(decimal.Decimal('0.00'), rounding=decimal.ROUND_HALF_UP)
            except (ValueError, decimal.InvalidOperation):
                monto_gasto = decimal.Decimal('0.00')

            cursor.execute(insert_fact_sql, (
                clave_hogar, clave_ubicacion, clave_tiempo, clave_ingreso, clave_tenencia,
                clave_tipo_vivienda, clave_infraestructura, clave_servicio, clave_trabajador_domestico,
                str(monto_gasto)
            ))

    conn.commit()
    cursor.close()

def main():
    config = {
        'user': 'root',
        'password': 'CR!57!4nLR(',
        'host': 'localhost',
        'database': 'BaseDatosHogares',
        'raise_on_warnings': True
    }

    csv_file_path = 'Archivos reducidos\Householdl_limpio_traducido.csv'

    conn = connect_to_database(config)
    if conn:
        try:
            load_data_from_csv(csv_file_path, conn)
        finally:
            conn.close()

if __name__ == "__main__":
    main()