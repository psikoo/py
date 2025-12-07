

import sqlite3
from datetime import datetime

DB_NAME = 'gestion_empleados.db'

def setup_db():
    """Crea la tabla de empleados si no existe al iniciar la aplicación."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS empleados (
            codigo_empleado INTEGER PRIMARY KEY AUTOINCREMENT,
            apellidos_nombre TEXT NOT NULL,
            nif TEXT UNIQUE NOT NULL,
            naf TEXT UNIQUE NOT NULL,
            genero TEXT,
            fecha_nacimiento TEXT,
            fecha_inicio TEXT NOT NULL,
            direccion TEXT,
            telefono TEXT,
            email TEXT,
            departamento TEXT,
            puesto TEXT,
            salario_mensual REAL NOT NULL,
            numero_pagas INTEGER NOT NULL,
            ccc TEXT,
            fecha_baja TEXT -- Campo para la fecha de baja (NULL si está en alta)
        )
    ''')
    conn.commit()
    conn.close()
    
def get_column_names(cursor):
    """Función auxiliar para obtener los nombres de las columnas de la tabla."""
    return [description[0] for description in cursor.description]

def insert_empleado(datos):
    """Inserta un nuevo empleado en la base de datos."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    campos = [
        'apellidos_nombre', 'nif', 'naf', 'genero', 'fecha_nacimiento', 
        'fecha_inicio', 'direccion', 'telefono', 'email', 'departamento', 
        'puesto', 'salario_mensual', 'numero_pagas', 'ccc'
    ]
              
    placeholders = ', '.join(['?' for _ in campos])
    
    query = f"INSERT INTO empleados ({', '.join(campos)}) VALUES ({placeholders})"
    
    try:
        cursor.execute(query, datos)
        conn.commit()
        return True, "Empleado insertado con éxito."
    except sqlite3.IntegrityError:
        return False, "Error de integridad: El NIF o NAF ya existe."
    except Exception as e:
        return False, f"Error al insertar en la DB: {e}"
    finally:
        conn.close()


def get_empleado(codigo):
    """Obtiene todos los datos de un empleado por su código."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    query = "SELECT * FROM empleados WHERE codigo_empleado = ?"
    cursor.execute(query, (codigo,))
    empleado = cursor.fetchone()
    
    conn.close()
    
    if empleado:
        columnas = get_column_names(cursor)
        return dict(zip(columnas, empleado))
    else:
        return None

def update_baja(codigo, fecha_baja):
    """Inserta la fecha de baja para un empleado existente."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    query = "UPDATE empleados SET fecha_baja = ? WHERE codigo_empleado = ?"
    
    try:
        cursor.execute(query, (fecha_baja, codigo))
        conn.commit()
        if cursor.rowcount > 0:
            return True, "Fecha de baja insertada con éxito."
        else:
            return False, "Código de empleado no encontrado."
    except Exception as e:
        return False, f"Error al actualizar la baja: {e}"
    finally:
        conn.close()


def get_all_empleados():
    """
    Obtiene todos los empleados *en alta* (sin fecha de baja).
    Necesario para la pantalla FICHERO.
    """
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    query = "SELECT * FROM empleados WHERE fecha_baja IS NULL OR fecha_baja = ''"
    cursor.execute(query)
    resultados = cursor.fetchall()
    
    columnas = get_column_names(cursor)
    empleados = [dict(zip(columnas, row)) for row in resultados]
    
    conn.close()
    return empleados


def calculate_age(fecha_nacimiento):
    """Calcula la edad a partir de una fecha de nacimiento (formato DD/MM/AAAA)."""
    try:
        if not fecha_nacimiento:
            return None
        
        fn = datetime.strptime(fecha_nacimiento, '%d/%m/%Y')
        hoy = datetime.now()
        
        edad = hoy.year - fn.year - ((hoy.month, hoy.day) < (fn.month, fn.day))
        return edad
    except ValueError:
        return None

def get_estadisticas():
    """Calcula todas las estadísticas requeridas para el INFORME."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    query = "SELECT genero, fecha_nacimiento, salario_mensual, numero_pagas FROM empleados WHERE fecha_baja IS NULL OR fecha_baja = ''"
    cursor.execute(query)
    activos = cursor.fetchall()
    conn.close()

    total_empleados = len(activos)
    
    if total_empleados == 0:
        return {
            'total_empleados': 0, 'media_edad_total': 0.0, 'retribucion_media_total': 0.0,
            'total_mujeres': 0, 'pct_mujeres': 0.0, 'media_edad_mujeres': 0.0, 'retribucion_media_mujeres': 0.0,
            'total_hombres': 0, 'pct_hombres': 0.0, 'media_edad_hombres': 0.0, 'retribucion_media_hombres': 0.0
        }

    sum_edad = 0
    count_edad = 0
    sum_salario_anual = 0
    
    sum_edad_m = 0
    count_edad_m = 0
    sum_salario_anual_m = 0
    total_m = 0
    
    sum_edad_h = 0
    count_edad_h = 0
    sum_salario_anual_h = 0
    total_h = 0

    for genero, fecha_nacimiento, salario_mensual, numero_pagas in activos:
        salario_anual = salario_mensual * numero_pagas
        sum_salario_anual += salario_anual
        
        edad = calculate_age(fecha_nacimiento)

        if genero.upper().startswith('M'):
            total_m += 1
            sum_salario_anual_m += salario_anual
            if edad is not None:
                sum_edad_m += edad
                count_edad_m += 1
        else: 
            total_h += 1
            sum_salario_anual_h += salario_anual
            if edad is not None:
                sum_edad_h += edad
                count_edad_h += 1
        
        if edad is not None:
            sum_edad += edad
            count_edad += 1

    media_edad_total = sum_edad / count_edad if count_edad > 0 else 0.0
    retribucion_media_total = sum_salario_anual / total_empleados
    
    pct_mujeres = (total_m / total_empleados) * 100
    pct_hombres = (total_h / total_empleados) * 100
    
    media_edad_mujeres = sum_edad_m / count_edad_m if count_edad_m > 0 else 0.0
    retribucion_media_mujeres = sum_salario_anual_m / total_m if total_m > 0 else 0.0
    
    media_edad_hombres = sum_edad_h / count_edad_h if count_edad_h > 0 else 0.0
    retribucion_media_hombres = sum_salario_anual_h / total_h if total_h > 0 else 0.0

    return {
        'total_empleados': total_empleados,
        'media_edad_total': media_edad_total,
        'retribucion_media_total': retribucion_media_total,
        
        'total_mujeres': total_m,
        'pct_mujeres': pct_mujeres,
        'media_edad_mujeres': media_edad_mujeres,
        'retribucion_media_mujeres': retribucion_media_mujeres,
        
        'total_hombres': total_h,
        'pct_hombres': pct_hombres,
        'media_edad_hombres': media_edad_hombres,
        'retribucion_media_hombres': retribucion_media_hombres
    }