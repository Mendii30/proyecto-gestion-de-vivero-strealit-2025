import streamlit as st
import pandas as pd
import random as sd
from datetime import datetime

# --- CONFIGURACIÓN INICIAL Y DATOS SIMULADOS ---
# st.set_page_config(layout="wide", title="Sistema de Gestión de Vivero: Punto de Venta")

# 1. Datos que deberían venir de la BD (con Stock incluido para la simulación)
if 'clientes_data' not in st.session_state:
    st.session_state.clientes_data = [
        {'id_clientes': 1, 'nombre': 'Juan Pérez'},
        {'id_clientes': 2, 'nombre': 'María López'},
        {'id_clientes': 3, 'nombre': 'Cliente Anónimo'},
    ]

if 'plantas_data' not in st.session_state:
    st.session_state.plantas_data = [
        {'id_plantas': 100, 'nombre': 'Rosa Roja', 'precio': 12.50, 'stock_disponible': 15},
        {'id_plantas': 101, 'nombre': 'Cactus Saguaro', 'precio': 35.00, 'stock_disponible': 5},
        {'id_plantas': 102, 'nombre': 'Lavanda', 'precio': 8.00, 'stock_disponible': 40},
    ]

# 2. Estado de la Sesión para los ítems de la Venta y el Historial
if 'venta_items' not in st.session_state:
    st.session_state.venta_items = [] # El "carrito" o Detalle_Plantas_Ventas temporal
if 'ventas_finalizadas' not in st.session_state:
    st.session_state.ventas_finalizadas = [] # Historial de Venta


# --- FUNCIONES DE AYUDA (Para buscar datos) ---

def get_cliente_names():
    """Retorna una lista de nombres de clientes."""
    nombres = []
    for c in st.session_state.clientes_data:
        nombres.append(c['nombre'])
    return nombres

def get_planta_info(nombre_planta):
    """Retorna el diccionario completo de una planta por su nombre."""
    for p in st.session_state.plantas_data:
        if p['nombre'] == nombre_planta:
            return p
    return None

# =========================================================
# TÍTULO Y SECCIÓN 1: AGREGAR ÍTEMS A LA VENTA
# =========================================================

st.title("🛒 Punto de Venta (PDV) - Vivero")
st.markdown("---")

st.header("1. Agregar Ítems a la Venta")

# Obtener lista de plantas para el selector
plantas_disponibles = [p['nombre'] for p in st.session_state.plantas_data]

# DEFINICIÓN DE COLUMNAS
col_item, col_cant, col_btn = st.columns([3, 1, 1])

with col_item:
    planta_seleccionada = st.selectbox("Seleccione la Planta", plantas_disponibles, key="sel_planta")

with col_cant:
    cantidad_item = st.number_input("Cantidad", min_value=1, value=1, step=1, key="cant_item")

with col_btn:
    st.markdown("##") # Espacio para alinear
    agregar_item_button = st.button("➕ Agregar a Detalle")

# --- LÓGICA AL PRESIONAR 'Agregar a Detalle' ---
if agregar_item_button:
    
    # Obtener info de la planta
    planta_info = get_planta_info(planta_seleccionada)
    
    # Validación básica y de stock
    if planta_info and cantidad_item > 0:
        
        stock_actual = planta_info['stock_disponible'] # Obtener el stock simulado
        
        if cantidad_item > stock_actual:
            # ERROR DE STOCK
            st.error(f"❌ Stock Insuficiente: Solo quedan **{stock_actual}** unidades de {planta_seleccionada}.")
        
        else:
            # ÉXITO: Agregar al carrito temporal
            subtotal = planta_info['precio'] * cantidad_item
            
            nuevo_item = {
                "id_planta": planta_info['id_plantas'],
                "Planta": planta_seleccionada,
                "Precio_Unitario": planta_info['precio'],
                "Cantidad": cantidad_item,
                "Subtotal": subtotal
            }
            
            # Añadir al detalle
            st.session_state.venta_items.append(nuevo_item)
            
            # SIMULACIÓN DE DESCUENTO DE STOCK (Solo en la simulación de session_state)
            for p in st.session_state.plantas_data:
                if p['nombre'] == planta_seleccionada:
                    p['stock_disponible'] -= cantidad_item
                    break
                    
            st.success(f"Item agregado: {cantidad_item} x {planta_seleccionada}. Stock restante: {planta_info['stock_disponible']}")
            
            # st.rerun() # Opcional: para refrescar la interfaz inmediatamente

    else:
        st.error("Error en la selección o cantidad inválida.")

# =========================================================
# SECCIÓN DE DETALLE Y CÁLCULO DE TOTAL
# =========================================================

st.subheader("Detalle de la Venta Actual")

total_venta = 0.00

if st.session_state.venta_items:
    df_detalle = pd.DataFrame(st.session_state.venta_items)
    
    # Cálculo del Total
    total_venta = df_detalle['Subtotal'].sum()
    
    col_detalle, col_total = st.columns([3, 1])
    with col_detalle:
        st.dataframe(
            df_detalle[['Planta', 'Precio_Unitario', 'Cantidad', 'Subtotal']].style.format({"Precio_Unitario": "${:.2f}", "Subtotal": "${:.2f}"}), 
            use_container_width=True
        )
    with col_total:
        st.metric(label="TOTAL DE LA VENTA", value=f"${total_venta:,.2f}")
        
else:
    st.info("Aún no se han agregado ítems al detalle de esta venta.")


# =========================================================
# SECCIÓN 2: FINALIZACIÓN DE LA VENTA (st.form)
# =========================================================
st.markdown("---")
st.header("2. Finalizar Transacción")

with st.form(key='finalizar_venta_form'):
    
    col_cliente, col_comentario = st.columns(2)
    
    with col_cliente:
        cliente_seleccionado = st.selectbox("Cliente", get_cliente_names(), key="sel_cliente")
        
    with col_comentario:
        comentario = st.text_input("Comentario (Opcional)", key="comentario_v")
        
    # El botón toma el valor actual de total_venta
    guardar_venta_button = st.form_submit_button(label=f"💰 REGISTRAR VENTA POR ${total_venta:,.2f}")

# --- LÓGICA DE PROCESAMIENTO FINAL ---
if guardar_venta_button:
    
    # Validación
    if not st.session_state.venta_items:
        st.error("❌ No se puede registrar la venta. No hay ítems en el detalle.")
    
    else:
        # Simulación de Guardado
        venta_id = sd.randint(5000, 9999)
        
        registro_venta = {
            "id_venta": venta_id,
            "total_venta": total_venta,
            "comentario_venta": comentario,
            "cliente": cliente_seleccionado,
            "fecha_venta": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "detalle_items": st.session_state.venta_items
        }
        
        st.session_state.ventas_finalizadas.append(registro_venta)
        
        st.success(f"🎉 ¡Venta No. {venta_id} registrada con éxito por ${total_venta:,.2f}!")
        
        # Limpieza del estado
        st.session_state.venta_items = []


# =========================================================
# 3. VISUALIZACIÓN DE VENTAS FINALIZADAS
# =========================================================
if st.session_state.ventas_finalizadas:
    st.write("---")
    st.header("Historial de Ventas")
    
    historial_display = []
    for v in st.session_state.ventas_finalizadas:
        historial_display.append({
            "ID Venta": v['id_venta'],
            "Cliente": v['cliente'],
            "Total": v['total_venta'],
            "Ítems": len(v['detalle_items']),
            "Fecha": v['fecha_venta']
        })
        
    df_historial = pd.DataFrame(historial_display)
    st.dataframe(df_historial.style.format({"Total": "${:,.2f}"}), use_container_width=True)