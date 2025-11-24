import streamlit as st
import pandas as pd
from database.consultas import get_all_categorias, create_categoria, update_categoria, delete_categoria

def categorias_page():
    st.title("🏷️ Gestión de Categorías")
    st.markdown("---")

    # Si estamos en modo edición, cargamos el registro
    if 'editando_categoria_id' not in st.session_state:
        st.session_state.editando_categoria_id = None
        
    # Variables para manejar la edición
    id_a_editar = st.session_state.editando_categoria_id
    nombre_actual = ""
    
    # Si estamos editando, buscamos el nombre actual
    if id_a_editar:
        categorias = get_all_categorias()
        for cat in categorias:
            if cat['id_categoria'] == id_a_editar:
                nombre_actual = cat['id_nombre']
                break

    # 💡 Formulario de CREAR/MODIFICAR
    st.header("Modificar Categoría" if id_a_editar else "Crear Nueva Categoría")
    
    with st.form("form_categoria", clear_on_submit=not id_a_editar):
        
        nuevo_nombre = st.text_input("Nombre de la Categoría", 
                                     value=nombre_actual, 
                                     key="in_nombre_cat")
        
        submit_label = "✅ Guardar Cambios" if id_a_editar else "➕ Registrar Categoría"
        submit_button = st.form_submit_button(submit_label)

        if submit_button:
            if not nuevo_nombre:
                st.error("El nombre de la categoría es obligatorio.")
            else:
                if id_a_editar:
                    # Lógica de ACTUALIZACIÓN (U)
                    if update_categoria(id_a_editar, nuevo_nombre):
                        st.success(f"Categoría ID {id_a_editar} actualizada a '{nuevo_nombre}'.")
                        st.session_state.editando_categoria_id = None # Sale del modo edición
                        st.rerun()
                    else:
                        st.error("Error al actualizar la categoría.")
                else:
                    # Lógica de CREACIÓN (C)
                    if create_categoria(nuevo_nombre):
                        st.success(f"Categoría '{nuevo_nombre}' registrada con éxito.")
                        st.rerun() # Refresca la tabla
                    else:
                        st.error("Error al registrar la categoría.")

    st.markdown("---")
    
    # 💡 Tabla de LECTURA (R) y Acciones (U/D)
    st.header("Listado de Categorías")
    
    categorias = get_all_categorias() 
    
    if categorias:
        df = pd.DataFrame(categorias)
        
        # Muestra la tabla de manera simple y con botones
        for index, row in df.iterrows():
            col1, col2, col3, col4 = st.columns([1, 4, 1, 1])
            
            id_cat = row['id_categoria']
            
            col1.write(str(id_cat))
            col2.write(row['id_nombre'])
            
            # Botón de EDICIÓN (U)
            if col3.button('✏️', key=f'edit_cat_{id_cat}'):
                st.session_state.editando_categoria_id = id_cat
                st.rerun()

            # Botón de ELIMINACIÓN (D)
            if col4.button('🗑️', key=f'delete_cat_{id_cat}'):
                # Lógica de ELIMINACIÓN (D)
                if delete_categoria(id_cat):
                    st.success(f"Categoría '{row['id_nombre']}' eliminada.")
                    st.rerun()
                else:
                    st.error("❌ Error al eliminar. Asegúrate de que no tenga plantas asociadas.")
    else:
        st.info("No hay categorías registradas en la base de datos.")

# Ejecutar la página
categorias_page()