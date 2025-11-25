import streamlit as st
import pandas as pd
from database.consultas import get_all_clientes, create_cliente, delete_cliente, get_connection

def update_cliente(id_cliente, nombre, apellido, email, telefono, direccion):
    """Función auxiliar para actualizar cliente (Agregar acá o en consultas.py)"""
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor()
            sql = "UPDATE Clientes SET nombre=%s, apellido=%s, email=%s, telefono=%s, direccion=%s WHERE id_clientes=%s"
            cursor.execute(sql, (nombre, apellido, email, telefono, direccion, id_cliente))
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            st.error(f"Error: {e}")
    return False

def clientes_page():
    st.header("👥 Gestión de Clientes")
    
    # Pestañas para organizar mejor
    tab1, tab2, tab3 = st.tabs(["📝 Registrar", "✏️ Modificar", "🗑️ Eliminar"])

    # --- PESTAÑA 1: ALTA ---
    with tab1:
        with st.form("form_cliente"):
            c1, c2 = st.columns(2)
            nombre = c1.text_input("Nombre")
            apellido = c2.text_input("Apellido")
            email = c1.text_input("Email")
            telefono = c2.text_input("Teléfono")
            direccion = st.text_input("Dirección")
            
            if st.form_submit_button("Registrar Cliente"):
                if create_cliente(nombre, apellido, email, telefono, direccion):
                    st.success("Cliente creado")
                    st.rerun()
                else:
                    st.error("Error al crear")

    # Cargar lista de clientes para usar en los selectores
    lista_clientes = get_all_clientes()
    # Diccionario: "Nombre Apellido" -> ID
    mapa_clientes = {f"{c['nombre']} {c['apellido']} (ID: {c['id_clientes']})": c for c in lista_clientes} if lista_clientes else {}

    # --- PESTAÑA 2: MODIFICAR (reciente) ---
    with tab2:
        if mapa_clientes:
            seleccionado = st.selectbox("Seleccionar Cliente a Editar", list(mapa_clientes.keys()))
            datos = mapa_clientes[seleccionado]
            
            st.info("Modifique los datos necesarios:")
            with st.form("form_editar_cliente"):
                c1, c2 = st.columns(2)
                # Pre-cargamos los datos actuales
                new_nombre = c1.text_input("Nombre", value=datos['nombre'])
                new_apellido = c2.text_input("Apellido", value=datos['apellido'])
                new_email = c1.text_input("Email", value=datos['email'])
                new_telefono = c2.text_input("Teléfono", value=datos['telefono'])
                new_direccion = st.text_input("Dirección", value=datos.get('direccion', '')) # .get por si es None
                
                if st.form_submit_button("💾 Guardar Cambios"):
                    if update_cliente(datos['id_clientes'], new_nombre, new_apellido, new_email, new_telefono, new_direccion):
                        st.success("Cliente actualizado correctamente")
                        st.rerun()
        else:
            st.warning("No hay clientes para editar.")

    # --- PESTAÑA 3: ELIMINAR (codigo reciente para ser más intuitivo) ---
    with tab3:
        if mapa_clientes:
            a_borrar = st.selectbox("Seleccionar Cliente a Eliminar", list(mapa_clientes.keys()), key="borrar_cli")
            
            st.warning(f"¿Seguro que desea eliminar a **{a_borrar}**? Esta acción no se puede deshacer.")
            if st.button("❌ Eliminar Definitivamente"):
                id_borrar = mapa_clientes[a_borrar]['id_clientes']
                if delete_cliente(id_borrar):
                    st.success("Cliente eliminado")
                    st.rerun()
                else:
                    st.error("No se puede eliminar (posiblemente tenga ventas asociadas).")
        else:
            st.info("No hay clientes para eliminar.")

    # Listado general abajo
    st.markdown("---")
    st.subheader("Listado Completo")
    if lista_clientes:
        st.dataframe(pd.DataFrame(lista_clientes))

clientes_page()