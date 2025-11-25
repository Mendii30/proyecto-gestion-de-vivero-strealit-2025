import streamlit as st
import pandas as pd
from database.consultas import get_all_plantas, create_planta, delete_planta, get_all_categorias, get_connection

def update_planta(id_planta, nombre, precio, stock, id_categoria):
    """Función local para actualizar planta"""
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor()
            sql = "UPDATE Plantas SET nombre=%s, precio=%s, stock=%s, id_categoria=%s WHERE id_plantas=%s"
            cursor.execute(sql, (nombre, precio, stock, id_categoria, id_planta))
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            st.error(f"Error: {e}")
    return False

def plantas_page():
    st.header("🌿 Gestión de Plantas")
    
    tab1, tab2, tab3 = st.tabs(["📝 Nueva Planta", "✏️ Editar Precio/Stock", "🗑️ Eliminar"])

    # Datos necesarios
    categorias = get_all_categorias()
    mapa_cat = {c['id_nombre']: c['id_categoria'] for c in categorias} if categorias else {}
    
    plantas = get_all_plantas()
    mapa_plantas = {f"{p['nombre']} (${p['precio']})" : p for p in plantas} if plantas else {}

    # --- PESTAÑA 1: CREAR ---
    with tab1:
        with st.form("form_planta"):
            c1, c2 = st.columns(2)
            nombre = c1.text_input("Nombre Planta")
            precio = c2.number_input("Precio", min_value=0.0, step=10.0)
            stock = c1.number_input("Stock Inicial", min_value=0, step=1)
            cat_sel = c2.selectbox("Categoría", list(mapa_cat.keys()))
            
            if st.form_submit_button("Guardar Planta"):
                if create_planta(nombre, precio, stock, mapa_cat[cat_sel]):
                    st.success("Planta guardada")
                    st.rerun()

    # --- PESTAÑA 2: MODIFICAR (reciente) ---
    with tab2:
        if mapa_plantas:
            p_sel = st.selectbox("Elegir Planta", list(mapa_plantas.keys()))
            datos_p = mapa_plantas[p_sel]
            
            with st.form("form_edit_planta"):
                col_a, col_b = st.columns(2)
                new_nombre = col_a.text_input("Nombre", value=datos_p['nombre'])
                new_precio = col_b.number_input("Precio", value=float(datos_p['precio']))
                new_stock = col_a.number_input("Stock", value=int(datos_p['stock']))
                
                # Buscar la categoría actual para ponerla como default
                cat_actual_index = 0
                if 'categoria_nombre' in datos_p and datos_p['categoria_nombre'] in list(mapa_cat.keys()):
                    cat_actual_index = list(mapa_cat.keys()).index(datos_p['categoria_nombre'])
                
                new_cat = col_b.selectbox("Categoría", list(mapa_cat.keys()), index=cat_actual_index)
                
                if st.form_submit_button("Actualizar Datos"):
                    if update_planta(datos_p['id_plantas'], new_nombre, new_precio, new_stock, mapa_cat[new_cat]):
                        st.success("Planta actualizada")
                        st.rerun()
        else:
            st.info("No hay plantas para editar.")

    # --- PESTAÑA 3: ELIMINAR (codigo reciente para ser más intuitivo) ---
    with tab3:
        if mapa_plantas:
            borrar_sel = st.selectbox("Elegir Planta a Borrar", list(mapa_plantas.keys()), key="del_planta")
            if st.button("🗑️ Eliminar Planta"):
                id_p = mapa_plantas[borrar_sel]['id_plantas']
                if delete_planta(id_p):
                    st.success("Planta eliminada")
                    st.rerun()
                else:
                    st.error("No se pudo eliminar.")

    st.markdown("---")
    if plantas:
        st.dataframe(pd.DataFrame(plantas))

plantas_page()