# pagina/proveedores_crud.py

import streamlit as st
import pandas as pd
# 💡 CÓDIGO MODULAR: Importamos solo la lógica de consultas, no la conexión
from database.consultas import get_all_proveedores, create_proveedor 

def proveedores_page():
    st.title("🚚 Gestión de Proveedores")
    
    # --- Formulario de CREACIÓN (C) ---
    with st.form("form_crear_proveedor"):
        st.subheader("Registrar Nuevo Proveedor")
        
        col1, col2 = st.columns(2)
        nombre = col1.text_input("Nombre")
        telefono = col1.text_input("Teléfono")
        email = col2.text_input("Email")
        
        submit = st.form_submit_button("➕ Registrar")

        if submit:
            if create_proveedor(nombre, telefono, email):
                st.success(f"Proveedor '{nombre}' registrado con éxito en MySQL.")
                st.rerun() # Para refrescar la tabla
            else:
                st.error("Error al registrar proveedor.")

    st.markdown("---")

    # --- Tabla de LECTURA (R) ---
    st.subheader("Listado de Proveedores")
    
    # 💡 LECTURA: Llamada al módulo de consultas para obtener datos
    data = get_all_proveedores() 
    
    if data:
        df = pd.DataFrame(data)
        st.dataframe(df, use_container_width=True)
    else:
        st.info("No hay proveedores registrados.")

# Llamada a la función principal de la página
proveedores_page()