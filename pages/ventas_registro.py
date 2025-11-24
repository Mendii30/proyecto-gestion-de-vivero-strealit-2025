import streamlit as st
import pandas as pd
from database.consultas import get_all_plantas, get_all_clientes, registrar_venta_db, get_historial_ventas

def ventas_page():
    st.title("🛒 Punto de Venta (Conectado a BD)")
    st.markdown("---")

    # 1. Inicializar el carrito
    if 'carrito_ventas' not in st.session_state:
        st.session_state.carrito_ventas = []

    # 2. MENSAJE DE ÉXITO QUE NO DESAPARECE
    if 'venta_exitosa_id' not in st.session_state:
        st.session_state.venta_exitosa_id = None

    if st.session_state.venta_exitosa_id:
        st.balloons()
        st.success(f"✅ ¡Venta #{st.session_state.venta_exitosa_id} registrada con éxito!")
        st.session_state.venta_exitosa_id = None

    # 3. Cargar datos frescos
    try:
        plantas_bd = get_all_plantas()
        clientes_bd = get_all_clientes()
    except Exception as e:
        st.error(f"Error de conexión: {e}")
        return

    # --- SECCIÓN PRINCIPAL: VENTA ---
    col_izq, col_der = st.columns([2, 1])

    with col_izq:
        st.subheader("1. Seleccionar Productos")
        if plantas_bd:
            mapa_plantas = {p['nombre']: p for p in plantas_bd}
            nombre_seleccionado = st.selectbox("Buscar Planta", list(mapa_plantas.keys()))
            
            planta_actual = mapa_plantas[nombre_seleccionado]
            stock_actual = planta_actual['stock']
            precio_actual = float(planta_actual['precio'])
            
            # Colores de stock
            if stock_actual > 10:
                st.info(f"💰 Precio: **${precio_actual:,.2f}** | 📦 Stock: **{stock_actual}**")
            elif stock_actual > 0:
                st.warning(f"💰 Precio: **${precio_actual:,.2f}** | 📦 Stock: **{stock_actual}** (Bajo)")
            else:
                st.error(f"💰 Precio: **${precio_actual:,.2f}** | 📦 Stock: **AGOTADO**")
            
            cantidad = st.number_input("Cantidad", min_value=1, value=1)
            
            if st.button("➕ Agregar al Carrito"):
                if cantidad <= stock_actual:
                    subtotal = precio_actual * cantidad
                    item = {
                        "id_plantas": planta_actual['id_plantas'],
                        "nombre": planta_actual['nombre'],
                        "precio": precio_actual,
                        "cantidad": cantidad,
                        "subtotal": subtotal
                    }
                    st.session_state.carrito_ventas.append(item)
                    st.toast(f"Agregado: {planta_actual['nombre']}") 
                else:
                    st.error("❌ Stock insuficiente.")
        else:
            st.warning("No hay plantas cargadas.")

    with col_der:
        st.subheader("2. Detalle de Venta")
        if st.session_state.carrito_ventas:
            df_carrito = pd.DataFrame(st.session_state.carrito_ventas)
            st.dataframe(df_carrito[['nombre', 'cantidad', 'subtotal']], use_container_width=True, hide_index=True)
            
            total_pagar = df_carrito['subtotal'].sum()
            st.divider()
            st.metric("TOTAL", f"${total_pagar:,.2f}")
            
            if clientes_bd:
                mapa_clientes = {f"{c['nombre']} {c['apellido']}": c['id_clientes'] for c in clientes_bd}
                cliente_nombre = st.selectbox("Cliente", list(mapa_clientes.keys()))
                
                if st.button("✅ CONFIRMAR VENTA", type="primary"):
                    id_cliente_real = mapa_clientes[cliente_nombre]
                    
                    exito, id_venta = registrar_venta_db(id_cliente_real, total_pagar, st.session_state.carrito_ventas)
                    
                    if exito:
                        st.session_state.venta_exitosa_id = id_venta
                        st.session_state.carrito_ventas = [] 
                        st.rerun()
                    else:
                        st.error("Error al guardar en BD.")
            
            if st.button("🗑️ Vaciar Carrito"):
                st.session_state.carrito_ventas = []
                st.rerun()
        else:
            st.info("El carrito está vacío.")

    # --- ESTA ES LA SECCIÓN QUE TE FALTABA PARA VER LAS VENTAS ---
    st.markdown("---")
    st.subheader("📋 Últimas Ventas Realizadas (Historial)")
    
    try:
        historial = get_historial_ventas()
        if historial:
            df_hist = pd.DataFrame(historial)
            st.dataframe(
                df_hist,
                column_config={
                    "id_venta": "ID Venta",
                    "fecha_venta": st.column_config.DatetimeColumn("Fecha", format="D MMM YYYY, h:mm a"),
                    "total_venta": st.column_config.NumberColumn("Total", format="$%.2f"),
                    "cliente": "Cliente"
                },
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("Aún no hay ventas registradas en la base de datos.")
    except Exception as e:
        st.warning(f"No se pudo cargar el historial: {e}")

ventas_page()