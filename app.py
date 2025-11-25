import streamlit as st
from database.consultas import create_user, login_user

# Configuración de la página (Título y diseño)
st.set_page_config(page_title="Vivero Manager", layout="wide", page_icon="🌿")

def main():
    # Inicializar el estado de la sesión (si no existe, lo crea)
    if 'logged_in' not in st.session_state:
        st.session_state.logged_in = False
        st.session_state.username = ''
        st.session_state.rol = ''

    # --- LÓGICA DE LOGIN / REGISTRO ---
    if not st.session_state.logged_in:
        st.title("🔐 Sistema de Gestión de usuarios - Acceso Seguro")
        st.markdown("---")
        
        col1, col2, col3 = st.columns([1, 2, 1])
        
        with col2:
            menu_login = ["Iniciar Sesión", "Registrarse"]
            choice = st.selectbox("Seleccione una opción", menu_login)

            if choice == "Iniciar Sesión":
                with st.form("login_form"):
                    st.subheader("Ingreso al Sistema")
                    username = st.text_input("Usuario")
                    password = st.text_input("Contraseña", type='password')
                    submit_btn = st.form_submit_button("Entrar")
                    
                    if submit_btn:
                        user = login_user(username, password)
                        if user:
                            st.success(f"Bienvenido {username}")
                            st.session_state.logged_in = True
                            st.session_state.username = user['username']
                            st.session_state.rol = user['rol']
                            st.rerun()
                        else:
                            st.error("❌ Usuario o contraseña incorrectos")

            elif choice == "Registrarse":
                with st.form("register_form"):
                    st.subheader("Crear Nueva Cuenta")
                    new_user = st.text_input("Nuevo Usuario")
                    new_password = st.text_input("Nueva Contraseña", type='password')
                    confirm_password = st.text_input("Confirmar Contraseña", type='password')
                    register_btn = st.form_submit_button("Registrar")
                    
                    if register_btn:
                        if new_password == confirm_password:
                            if create_user(new_user, new_password):
                                st.success("✅ Cuenta creada exitosamente. Ahora puede iniciar sesión.")
                            else:
                                st.error("❌ Error: El usuario ya existe o hubo un problema.")
                        else:
                            st.warning("⚠️ Las contraseñas no coinciden.")

    # --- SISTEMA PRINCIPAL (Solo visible si está logueado) ---
    else:
        # BARRA LATERAL
        with st.sidebar:
            st.write(f"👤 Usuario: **{st.session_state.username}**")
            st.caption(f"Rol: {st.session_state.rol}")
            if st.button("Cerrar Sesión"):
                st.session_state.logged_in = False
                st.session_state.username = ''
                st.rerun()
            st.markdown("---")
        
        # PANTALLA DE INICIO (DASHBOARD)
        st.title(f"🌿 Panel Principal - Bienvenido, {st.session_state.username}")
        st.markdown("---")
        
        col1, col2 = st.columns([1, 2])
        
        with col1:
            st.info("👋 **Menú de Acceso Rápido**")
            st.markdown("""
            Utilice la barra lateral izquierda para navegar por los módulos:
            
            * **🛒 Registrar Ventas:** Punto de venta y facturación.
            * **👥 Clientes:** Gestión de cartera de clientes.
            * **🌿 Plantas:** Control de stock y precios.
            * **🏷️ Categorías:** Clasificación de productos.
            * **🚚 Proveedores:** Datos de contacto.
            """)
            
        with col2:
            st.success("✅ **Estado del Sistema:** Conectado y Seguro")
            # Puedes agregar métricas rápidas aquí si quieres en el futuro
            st.metric(label="Usuario Activo", value=st.session_state.username)

        # Pie de página
        st.markdown("---")
        st.caption("Sistema de Gestión de ventas de Vivero | Desarrollado con Streamlit y MySQL para Introducción a la Programación y Gestión y Administración de Bases de Datos 2025")
if __name__ == "__main__":
    main()