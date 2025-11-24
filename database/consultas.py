import mysql.connector
import hashlib
from database.connector import get_connection

# ==========================================
# 🚛 SECCIÓN PROVEEDORES
# ==========================================
def get_all_proveedores():
    conn = get_connection()
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM Proveedores")
        datos = cursor.fetchall()
        conn.close()
        return datos
    return []

def create_proveedor(nombre, telefono, email):
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor()
            sql = "INSERT INTO Proveedores (nombre_proveedor, telefono, email) VALUES (%s, %s, %s)"
            val = (nombre, telefono, email)
            cursor.execute(sql, val)
            conn.commit()
            conn.close()
            return True
        except mysql.connector.Error as err:
            print(f"Error proveedores: {err}")
            return False
    return False

# ==========================================
# 🏷️ SECCIÓN CATEGORÍAS
# ==========================================
def get_all_categorias():
    conn = get_connection()
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM Categorias ORDER BY id_nombre")
        datos = cursor.fetchall()
        conn.close()
        return datos
    return []

def create_categoria(nombre):
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor()
            sql = "INSERT INTO Categorias (id_nombre) VALUES (%s)"
            cursor.execute(sql, (nombre,))
            conn.commit()
            conn.close()
            return True
        except mysql.connector.Error as err:
            print(f"Error crear categoría: {err}")
            return False
    return False

def update_categoria(id_cat, nuevo_nombre):
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor()
            sql = "UPDATE Categorias SET id_nombre = %s WHERE id_categoria = %s"
            cursor.execute(sql, (nuevo_nombre, id_cat))
            conn.commit()
            conn.close()
            return True
        except mysql.connector.Error:
            return False
    return False

def delete_categoria(id_cat):
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor()
            sql = "DELETE FROM Categorias WHERE id_categoria = %s"
            cursor.execute(sql, (id_cat,))
            conn.commit()
            conn.close()
            return True
        except mysql.connector.Error:
            return False
    return False

# ==========================================
# 👥 SECCIÓN CLIENTES
# ==========================================
def get_all_clientes():
    conn = get_connection()
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM Clientes")
        datos = cursor.fetchall()
        conn.close()
        return datos
    return []

def create_cliente(nombre, apellido, email, telefono, direccion):
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor()
            sql = "INSERT INTO Clientes (nombre, apellido, email, telefono, direccion) VALUES (%s, %s, %s, %s, %s)"
            val = (nombre, apellido, email, telefono, direccion)
            cursor.execute(sql, val)
            conn.commit()
            conn.close()
            return True
        except mysql.connector.Error as err:
            print(f"Error cliente: {err}")
            return False
    return False

def delete_cliente(id_cliente):
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM Clientes WHERE id_clientes = %s", (id_cliente,))
            conn.commit()
            conn.close()
            return True
        except mysql.connector.Error:
            return False
    return False

# ==========================================
# 🌿 SECCIÓN PLANTAS
# ==========================================
def get_all_plantas():
    conn = get_connection()
    if conn:
        cursor = conn.cursor(dictionary=True)
        sql = """
        SELECT p.*, c.id_nombre as categoria_nombre
        FROM Plantas p
        LEFT JOIN Categorias c ON p.id_categoria = c.id_categoria
        """
        cursor.execute(sql)
        datos = cursor.fetchall()
        conn.close()
        return datos
    return []

def create_planta(nombre, precio, stock, id_categoria):
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor()
            sql = "INSERT INTO Plantas (nombre, precio, stock, id_categoria) VALUES (%s, %s, %s, %s)"
            val = (nombre, precio, stock, id_categoria)
            cursor.execute(sql, val)
            conn.commit()
            conn.close()
            return True
        except mysql.connector.Error as err:
            print(f"Error planta: {err}")
            return False
    return False

def delete_planta(id_planta):
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM Plantas WHERE id_plantas = %s", (id_planta,))
            conn.commit()
            conn.close()
            return True
        except mysql.connector.Error:
            return False
    return False

# ==========================================
# 🛒 SECCIÓN VENTAS
# ==========================================
def registrar_venta_db(id_cliente, total, carrito):
    conn = get_connection()
    if conn:
        try:
            conn.start_transaction()
            cursor = conn.cursor()

            # 1. Crear Venta
            sql_venta = "INSERT INTO Venta (total_venta, fecha_venta, id_cliente) VALUES (%s, NOW(), %s)"
            cursor.execute(sql_venta, (total, id_cliente))
            id_venta_generada = cursor.lastrowid

            # 2. Guardar Detalle y Descontar Stock
            sql_detalle = "INSERT INTO Detalle_Plantas_Ventas (fk_venta, fk_planta, cantidad, subtotal) VALUES (%s, %s, %s, %s)"
            sql_stock = "UPDATE Plantas SET stock = stock - %s WHERE id_plantas = %s"

            for item in carrito:
                val_detalle = (id_venta_generada, item['id_plantas'], item['cantidad'], item['subtotal'])
                cursor.execute(sql_detalle, val_detalle)
                cursor.execute(sql_stock, (item['cantidad'], item['id_plantas']))

            conn.commit()
            conn.close()
            return True, id_venta_generada
        
        except mysql.connector.Error as err:
            conn.rollback()
            print(f"Error transacción venta: {err}")
            return False, 0
    return False, 0

# ==========================================
# 📊 SECCIÓN HISTORIAL (ESTA ES LA QUE TE FALTA)
# ==========================================
def get_historial_ventas():
    """Trae las últimas 5 ventas con fecha y cliente."""
    conn = get_connection()
    if conn:
        cursor = conn.cursor(dictionary=True)
        # JOIN para ver el nombre del cliente en vez del ID
        sql = """
        SELECT 
            v.id_venta, 
            v.fecha_venta, 
            v.total_venta, 
            CONCAT(c.nombre, ' ', c.apellido) as cliente 
        FROM Venta v
        JOIN Clientes c ON v.id_cliente = c.id_clientes
        ORDER BY v.id_venta DESC
        LIMIT 5
        """
        cursor.execute(sql)
        datos = cursor.fetchall()
        conn.close()
        return datos
    return []

# ==========================================
# 🔐 SECCIÓN SEGURIDAD Y LOGIN (NUEVO)
# ==========================================

def make_hashes(password):
    """Genera un hash SHA-256 de la contraseña."""
    return hashlib.sha256(str.encode(password)).hexdigest()

def check_hashes(password, hashed_text):
    """Verifica si la contraseña coincide con el hash."""
    if make_hashes(password) == hashed_text:
        return True
    return False

def create_user(username, password):
    """Crea un nuevo usuario con contraseña hasheada."""
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor()
            # Hashing de la contraseña antes de guardar
            password_hash = make_hashes(password)
            
            sql = "INSERT INTO Usuarios (username, password_hash) VALUES (%s, %s)"
            cursor.execute(sql, (username, password_hash))
            conn.commit()
            conn.close()
            return True
        except mysql.connector.Error as err:
            print(f"Error al crear usuario: {err}")
            return False
    return False

def login_user(username, password):
    """Verifica credenciales."""
    conn = get_connection()
    if conn:
        cursor = conn.cursor(dictionary=True)
        sql = "SELECT * FROM Usuarios WHERE username = %s"
        cursor.execute(sql, (username,))
        user = cursor.fetchone()
        conn.close()
        
        if user:
            # Verificamos el hash
            if check_hashes(password, user['password_hash']):
                return user
    return None