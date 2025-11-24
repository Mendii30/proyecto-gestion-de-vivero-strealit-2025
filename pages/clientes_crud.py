import streamlit as st
import pandas as pd
from database.consultas import get_all_clientes, create_cliente, delete_cliente

def clientes_page():
    st.header("👥 Gestión de Clientes")

    # --- Formulario de Alta ---
    with st.form("form_cliente"):
        c1, c2 = st.columns(2)
        nombre = c1.text_input("Nombre")
        apellido = c2.text_input("Apellido")
        email = c1.text_input("Email")
        telefono = c2.text_input("Teléfono")
        direccion = st.text_input("Dirección")
        
        if st.form_submit_button("Registrar Cliente"):
            if nombre and apellido:
                if create_cliente(nombre, apellido, email, telefono, direccion):
                    st.success("Cliente creado")
                    st.rerun()
                else:
                    st.error("Error al crear cliente")
            else:
                st.warning("Nombre y Apellido obligatorios")

    # --- Listado ---
    st.subheader("Cartera de Clientes")
    clientes = get_all_clientes()
    if clientes:
        df = pd.DataFrame(clientes)
        st.dataframe(df, use_container_width=True)
        
        # Eliminación simple por ID (para probar)
        with st.expander("Borrar Cliente"):
            id_to_del = st.number_input("ID Cliente a borrar", min_value=1, step=1)
            if st.button("Eliminar"):
                if delete_cliente(id_to_del):
                    st.success("Eliminado")
                    st.rerun()
                else:
                    st.error("No se pudo eliminar (quizás tiene ventas asociadas)")
    else:
        st.info("No hay clientes registrados.")

# Ejecutar
clientes_page()