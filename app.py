import os
import tempfile
import streamlit as st
from core.pdf_extractor import TecnoandinaPDFExtractor
from core.comparative_pdf_extractor import ComparativeGroupPDFExtractor
from core.ppt_generator import ExecutivePPTGenerator

# Configuración de página
st.set_page_config(
    page_title="Generador Ejecutivo Agrosuper",
    page_icon="🐷",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Estilos CSS corporativos
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(90deg, #1B365D 0%, #264B82 100%);
        padding: 1.5rem 2rem;
        border-radius: 10px;
        border-bottom: 5px solid #E87722;
        color: white;
        margin-bottom: 1.5rem;
    }
    .main-header h1 {
        color: white;
        margin: 0;
        font-size: 1.8rem;
    }
    .main-header p {
        color: #E2E8F0;
        margin: 0.3rem 0 0 0;
        font-size: 0.95rem;
    }
    .stButton>button[kind="primary"] {
        background-color: #E87722;
        color: white;
        border: none;
        font-weight: bold;
        padding: 0.65rem 1.5rem;
        border-radius: 8px;
        width: 100%;
        font-size: 1.05rem;
    }
    .stButton>button[kind="primary"]:hover {
        background-color: #D06516;
        color: white;
    }
</style>
""", unsafe_allow_html=True)

# Encabezado Principal
st.markdown("""
<div class="main-header">
    <h1>📊 Generador Ejecutivo de Ventilación - Agrosuper</h1>
    <p>Automatización de Reportes Semanales (Torre de Control Reproductora Cerdos)</p>
</div>
""", unsafe_allow_html=True)

# Barra Lateral: Configuración General y Estilo Visual
with st.sidebar:
    logo_sidebar = os.path.join("assets", "logo_agrosuper.png")
    if os.path.exists(logo_sidebar):
        st.image(logo_sidebar, use_container_width=True)

    st.header("⚙️ Configuración del Reporte")
    semana_input = st.text_input("Semana / Título de Portada", value="SEMANA 44")
    autor_input = st.text_input("Responsable Técnico", value="Alex Retamal Lobos")

    st.divider()
    st.subheader("🎨 Estilo Visual de la Presentación")
    estilo_opcion = st.radio(
        "Selecciona el diseño de las diapositivas:",
        options=["Corporativo Agrosuper", "Estilo Gamma (Minimalista)"],
        index=0,
        help="Corporativo Agrosuper usa azul marino y naranja; Estilo Gamma usa diseño limpio con tarjetas verdes."
    )
    estilo_codigo = "gamma" if "Gamma" in estilo_opcion else "agrosuper"

    st.divider()
    st.info(
        "💡 **Flujo de trabajo:**\n"
        "1. Sube el PDF semanal de Tecnoandina.\n"
        "2. (Opcional) Sube el PDF comparativo entre grupos.\n"
        "3. Completa gestión semanal y emergencias.\n"
        "4. Descarga tu PowerPoint listo."
    )

# Cuerpo Principal en 2 Columnas
col_izq, col_der = st.columns([1, 1], gap="large")

with col_izq:
    # -------------------------------------------------------------------------
    # SECCIÓN 1: REPORTE PRINCIPAL PDF
    # -------------------------------------------------------------------------
    with st.container(border=True):
        st.subheader("1. Reporte Semanal de Tecnoandina (PDF)")
        st.caption("Si no adjuntas un PDF, el sistema utilizará los datos base por defecto.")
        uploaded_pdf = st.file_uploader(
            "Arrastra o selecciona el PDF semanal de alertas",
            type=["pdf"],
            key="pdf_semanal"
        )
        if uploaded_pdf:
            st.success(f"✅ PDF semanal cargado: **{uploaded_pdf.name}**")

    # -------------------------------------------------------------------------
    # SECCIÓN 2: COMPARATIVA TÉRMICA ENTRE GRUPOS (NUEVO)
    # -------------------------------------------------------------------------
    with st.container(border=True):
        st.subheader("2. Comparativa Térmica Entre Grupos (PDF Opcional)")
        st.caption("Agrega una diapositiva con el gráfico 'Perfil por hora del día' y métricas comparativas (ej. Grupo 5 vs Grupo 8).")
        uploaded_comparativo_pdf = st.file_uploader(
            "Arrastra o selecciona el PDF comparativo entre grupos",
            type=["pdf"],
            key="pdf_comparativo"
        )
        if uploaded_comparativo_pdf:
            st.success(f"✅ PDF comparativo cargado: **{uploaded_comparativo_pdf.name}**")

    # -------------------------------------------------------------------------
    # SECCIÓN 3: GESTIÓN SEMANAL Y REUNIONES
    # -------------------------------------------------------------------------
    with st.container(border=True):
        st.subheader("3. Gestión Semanal, Reuniones y Observaciones")
        texto_obs = st.text_area(
            "Bitácora de acuerdos, reuniones y mejoras en terreno:",
            height=155,
            value=(
                "Revisión conjunta con equipo de mantención para normalizar enlaces en Grupo 20 y Grupo 28.\n"
                "Verificación física de sondas desconectadas en Nido 2 de salas del Grupo 28.\n"
                "Seguimiento con Tecnoandina por cierre automático de alertas 'sin datos' en plataforma QA.\n"
                "Calibración preventiva de sensores de temperatura en maternidades con mayor desviación."
            )
        )
        foto_obs = st.file_uploader(
            "Imagen de apoyo para Gestión / Reuniones (Opcional)",
            type=["png", "jpg", "jpeg", "webp"],
            key="foto_obs"
        )

with col_der:
    # -------------------------------------------------------------------------
    # SECCIÓN 4: EMERGENCIAS Y CONTINGENCIAS
    # -------------------------------------------------------------------------
    with st.container(border=True):
        st.subheader("4. Emergencias y Contingencias en Terreno")
        titulo_emerg = st.text_input(
            "Título del Incidente / Emergencia:",
            value="Intermitencia de comunicación y caídas simultáneas en red"
        )
        detalle_emerg = st.text_area(
            "Diagnóstico e Impacto:",
            height=110,
            value=(
                "Se detectaron caídas simultáneas en 3 o más grupos concentradas en horario laboral.\n"
                "Pérdida temporal de visibilidad en paneles de control y acumulación de horas sin telemetría."
            )
        )
        acciones_emerg = st.text_area(
            "Acciones Correctivas / Preventivas:",
            height=110,
            value=(
                "Reinicio controlado de gateways de comunicación en pabellones afectados.\n"
                "Respaldo manual de temperaturas críticas por personal de turno durante ventana sin datos.\n"
                "Escalamiento a soporte técnico para estabilización de enlace central."
            )
        )
        fotos_emerg = st.file_uploader(
            "Fotografías de respaldo de la emergencia (Máximo 3 fotos)",
            type=["png", "jpg", "jpeg", "webp"],
            accept_multiple_files=True,
            key="fotos_emerg"
        )

st.divider()

# Botón de Generación y Descarga
col_btn_1, col_btn_2, col_btn_3 = st.columns([1, 2, 1])
with col_btn_2:
    generar_clicked = st.button("🚀 Generar Presentación Ejecutiva (.pptx)", type="primary")

if generar_clicked:
    with st.spinner("Extrayendo métricas, generando gráficos y construyendo diapositivas..."):
        with tempfile.TemporaryDirectory() as temp_dir:
            # 1. Procesar PDF principal
            if uploaded_pdf is not None:
                pdf_temp_path = os.path.join(temp_dir, "reporte_semanal.pdf")
                with open(pdf_temp_path, "wb") as f:
                    f.write(uploaded_pdf.getbuffer())
                extractor = TecnoandinaPDFExtractor(pdf_temp_path)
            else:
                extractor = TecnoandinaPDFExtractor("")

            datos_pdf = extractor.extraer_datos()

            # 2. Procesar PDF comparativo entre grupos (si se subió)
            datos_comparativo = None
            if uploaded_comparativo_pdf is not None:
                comp_temp_path = os.path.join(temp_dir, "comparativo_grupos.pdf")
                with open(comp_temp_path, "wb") as f:
                    f.write(uploaded_comparativo_pdf.getbuffer())
                comp_extractor = ComparativeGroupPDFExtractor(comp_temp_path)
                datos_comparativo = comp_extractor.extraer_datos()

            # 3. Guardar imágenes de usuario en carpeta temporal
            ruta_foto_obs = ""
            if foto_obs is not None:
                ruta_foto_obs = os.path.join(temp_dir, f"obs_{foto_obs.name}")
                with open(ruta_foto_obs, "wb") as f:
                    f.write(foto_obs.getbuffer())

            rutas_fotos_emerg = []
            if fotos_emerg:
                for idx, f_img in enumerate(fotos_emerg[:3]):
                    r_img = os.path.join(temp_dir, f"emerg_{idx}_{f_img.name}")
                    with open(r_img, "wb") as f:
                        f.write(f_img.getbuffer())
                    rutas_fotos_emerg.append(r_img)

            datos_usuario = {
                "semana": semana_input,
                "autor": autor_input,
                "texto_observaciones": texto_obs,
                "foto_observaciones": ruta_foto_obs,
                "titulo_emergencia": titulo_emerg,
                "detalle_emergencia": detalle_emerg,
                "acciones_emergencia": acciones_emerg,
                "fotos_emergencia": rutas_fotos_emerg,
            }

            # 4. Generar PowerPoint completo
            nombre_archivo = f"Reporte_Ventilacion_{semana_input.replace(' ', '_')}_{estilo_codigo.upper()}.pptx"
            output_pptx = os.path.join(temp_dir, nombre_archivo)

            generador = ExecutivePPTGenerator(output_pptx, estilo=estilo_codigo)
            generador.generar_presentacion_completa(datos_pdf, datos_usuario, datos_comparativo)

            with open(output_pptx, "rb") as f_out:
                pptx_bytes = f_out.read()

            st.success("✅ ¡Presentación generada exitosamente!")

            # Resumen de verificación rápida
            with st.expander("🔍 Ver datos extraídos aplicados a la presentación"):
                st.write(f"**Periodo Principal:** {datos_pdf['periodo']}")
                st.write(f"**Alertas Totales:** {datos_pdf['alertas_totales']} ({datos_pdf['alertas_por_dia']}/día)")
                st.write(f"**Disponibilidad Real:** {datos_pdf['disponibilidad_real']} | **Nidos Activos:** {datos_pdf['nidos_activos']}")
                if datos_comparativo:
                    st.divider()
                    st.write(f"**Comparativa Grupos:** {datos_comparativo.get('titulo')} ({datos_comparativo.get('periodo')})")
                    st.write(f"**Conclusión:** {datos_comparativo.get('conclusion')}")
                    if datos_comparativo.get("imagen_perfil_horario") and os.path.exists(datos_comparativo["imagen_perfil_horario"]):
                        st.image(datos_comparativo["imagen_perfil_horario"], caption="Gráfico Perfil por Hora del Día extraído")

            st.download_button(
                label=f"📥 Descargar {nombre_archivo}",
                data=pptx_bytes,
                file_name=nombre_archivo,
                mime="application/vnd.openxmlformats-officedocument.presentationml.presentation",
                type="primary"
            )