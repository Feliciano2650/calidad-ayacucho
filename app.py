import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime
import qrcode
from io import BytesIO
from PIL import Image

# --- CONFIGURACIÓN DE PÁGINA ---
st.set_page_config(page_title="Calidad Ayacucho Pro", page_icon="🏛️", layout="centered")

# --- ESTILO CSS AVANZADO (LOGO Y TARJETAS) ---
st.markdown("""
    <style>
    .main { background-color: #f0f2f6; }
    .stApp {
        background-image: linear-gradient(180deg, #ffffff 0%, #f0f2f6 100%);
    }
    .titulo-principal {
        color: #004A99;
        text-align: center;
        font-family: 'Helvetica Neue', sans-serif;
        font-weight: 800;
        margin-bottom: 0px;
    }
    .subtitulo {
        text-align: center;
        color: #666;
        margin-bottom: 20px;
    }
    /* Estilo para el contenedor del formulario */
    .stForm {
        background-color: white;
        padding: 30px;
        border-radius: 15px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.1);
    }
    </style>
    """, unsafe_allow_html=True)

# --- BASE DE DATOS ---
def crear_db():
    conn = sqlite3.connect('gestion_ayacucho.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS votos 
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, 
                  dependencia TEXT, agente_nro TEXT,
                  estrellas TEXT, comentario TEXT, fecha TEXT)''')
    conn.commit()
    conn.close()

crear_db()

# --- LOGO (Opcional) ---
# Si tenés un logo en la carpeta, se verá aquí. Si no, queda el espacio.
# Intenta cargar 'logo.png' si existe
try:
    logo = Image.open('logo.png')
    st.image(logo, width=150)
except:
    st.markdown("<h3 style='text-align: center; color: #004A99;'>🏛️ MUNICIPALIDAD DE AYACUCHO</h3>", unsafe_allow_html=True)

st.markdown("<h1 class='titulo-principal'>Gestión de Calidad</h1>", unsafe_allow_html=True)
st.markdown("<p class='subtitulo'>Tu opinión construye una ciudad mejor</p>", unsafe_allow_html=True)

tab1, tab2, tab3 = st.tabs(["🗳️ CALIFICAR", "📈 MÉTRICAS", "📲 SISTEMA QR"])

with tab1:
    with st.form("encuesta_pro", clear_on_submit=True):
        st.subheader("Detalles de la atención")
        
        oficinas = ["Hospital Municipal", "Palacio Municipal", "Juzgado de Faltas", 
                    "Obras Públicas", "Vialidad", "Servicios Urbanos", "Cultura"]
        
        col1, col2 = st.columns(2)
        with col1:
            dep = st.selectbox("Área / Oficina:", oficinas)
        with col2:
            agente = st.text_input("Nro de Agente:", placeholder="Ej: 104")
        
        st.markdown("---")
        st.markdown("**¿Cómo calificaría el trato recibido?**")
        # Selector de estrellas visual
        estrellas_visual = st.radio(
            "Seleccione una opción:",
            ["⭐", "⭐⭐", "⭐⭐⭐", "⭐⭐⭐⭐", "⭐⭐⭐⭐⭐"],
            index=2,
            horizontal=True
        )
        
        obs = st.text_area("Sugerencias o comentarios:", placeholder="Contanos tu experiencia...")
        
        enviar = st.form_submit_button("CONFIRMAR EVALUACIÓN")
        
        if enviar:
            conn = sqlite3.connect('gestion_ayacucho.db')
            c = conn.cursor()
            c.execute("INSERT INTO votos (dependencia, agente_nro, estrellas, comentario, fecha) VALUES (?,?,?,?,?)",
                      (dep, agente, estrellas_visual, obs, datetime.now().strftime("%d/%m/%Y %H:%M")))
            conn.commit()
            conn.close()
            st.success("¡Enviado con éxito! Gracias por colaborar.")
            st.balloons()

with tab2:
    clave = st.text_input("Acceso restringido", type="password")
    if clave == "ayacucho2026":
        st.title("Panel de Control Estratégico")
        conn = sqlite3.connect('gestion_ayacucho.db')
        df = pd.read_sql_query("SELECT * FROM votos", conn)
        conn.close()
        
        if not df.empty:
            # Convertimos las estrellas a números para el gráfico
            df['puntos'] = df['estrellas'].str.count('⭐')
            st.bar_chart(df.groupby('dependencia')['puntos'].mean())
            st.dataframe(df, use_container_width=True)
        else:
            st.info("Sin datos registrados.")

with tab3:
    st.subheader("Generador de Códigos QR")
    oficina_qr = st.selectbox("Dependencia para el QR:", oficinas)
    
    # IMPORTANTE: Reemplazá con tu IP real del CMD para probar en el celu
    url_local = "http://192.168.100.2:8501" 
    url_final = f"{url_local}/?oficina={oficina_qr.replace(' ', '_')}"
    
    if st.button("GENERAR QR"):
        qr = qrcode.make(url_final)
        buf = BytesIO()
        qr.save(buf, format="PNG")
        st.image(buf, width=250, caption=f"QR listo para imprimir: {oficina_qr}")
        st.download_button("DESCARGAR IMAGEN", buf.getvalue(), f"qr_{oficina_qr}.png", "image/png")