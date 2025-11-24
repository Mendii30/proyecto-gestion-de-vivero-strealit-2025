import streamlit as st
import pandas as pd
from database.consultas import get_all_plantas, create_planta, delete_planta, get_all_categorias

def plantas_page():
    st.header("🌿 Gestión de Plantas")

    # Traemos categorías para el selector
    lista_categorias = get_all_categorias()
    # Creamos un diccionario para mapear: "Nombre Categoria" -> ID
    opciones_cat = {cat['id_nombre']: cat['id_categoria'] for cat in lista_categorias} if lista_categorias else {}

    # --- Formulario ---
    with st.form("form_planta"):
        c1, c2 = st.columns(2)
        nombre = c1.text_input("Nombre Planta")
        precio = c2.number_input("Precio", min_value=0.0, step=0.5)
        stock = c1.number_input("Stock Inicial", min_value=0, step=1)
        
        # Selector inteligente
        cat_seleccionada = c2.selectbox("Categoría", list(opciones_cat.keys()))
        
        if st.form_submit_button("Guardar Planta"):
            if nombre and cat_seleccionada:
                id_cat_real = opciones_cat[cat_seleccionada] # Recuperamos el ID oculto
                if create_planta(nombre, precio, stock, id_cat_real):
                    st.success("Planta guardada")
                    st.rerun()
                else:
                    st.error("Error al guardar")
            else:
                st.warning("Faltan datos")

    # --- Tabla ---
    plantas = get_all_plantas()
    if plantas:
        st.dataframe(pd.DataFrame(plantas))
    else:
        st.info("No hay plantas registradas")

plantas_page()