import mysql.connector
from dotenv import load_dotenv
import os

# Carga las variables del archivo .env que está en la raíz del proyecto
load_dotenv()

def get_connection():
    """
    Establece y devuelve una conexión segura a la base de datos MySQL 
    utilizando las variables de entorno.
    """
    try:
        # 🔑 Usamos os.getenv() para leer las credenciales del archivo .env
        conn = mysql.connector.connect(
            host=os.getenv("MYSQL_HOST"),
            user=os.getenv("MYSQL_USER"),
            password=os.getenv("MYSQL_PASSWORD"),
            database=os.getenv("MYSQL_DATABASE")
        )
        return conn
    except mysql.connector.Error as err:
        # Si hay un error (ej: contraseña incorrecta, servidor apagado)
        print(f"ERROR: No se pudo conectar a MySQL. Revise el archivo .env y el servidor. Detalle: {err}")
        return None