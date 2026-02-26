import datetime
import streamlit as st
import io
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageColor

# Pregunta 1: Configuración del Entorno
st.set_page_config(page_title="🆔 ID-Gen Pro", layout="wide")
st.markdown(
    "<h1 style='display:flex;align-items:center;gap:10px;'>"
    "<span style='background:#6658EA;color:white;border-radius:6px;padding:2px 10px;font-size:1.2em;'>ID</span>"
    "<span style='color:#FF4B4B;'>ID-Gen Pro</span></h1>",
    unsafe_allow_html=True
)
st.caption("Proyecto Final: Generador de Identidad Corporativa")


# --- CONFIGURACIÓN DE DATOS ESTÁTICOS ---
NOMBRE_EMPLEADO = "JUAN PERÉZ"
CARGO_EMPLEADO = "Director de Marketing"
ID_EMPLEADO = "EMP-0001"
COLOR_MARCA = "#007bff"  # Azul corporativo

# --- RUTAS DE ARCHIVOS LOCALES ---
# Asegúrate de que 'perfil.jpg' y 'arial.ttf' estén en la misma carpeta
IMAGEN_PERFIL_PATH = "perfil.jpg"
FUENTE_PATH = "arial.ttf"

# --- PARÁMETROS DEL CARNET ---
ANCHO_CARNET = 400
ALTO_CARNET = 600

def load_font(size: int):
    # Intentar cargar la fuente local definida
    try:
        return ImageFont.truetype(FUENTE_PATH, size)
    except Exception:
        return ImageFont.load_default()

def make_round_photo(img: Image.Image, diameter: int) -> Image.Image:
    # Recorte circular de la foto (procesamiento base Pillow)
    img = img.convert("RGBA")
    fitted = ImageOps.fit(img, (180, 180), centering=(0.5, 0.5))
    mask = Image.new("L", (180, 180), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, 180, 180), fill=255)
    fitted.putalpha(mask)
    return fitted

def build_card(nombre: str, cargo: str, emp_id: str, photo_file, banner_hex: str) -> Image.Image:
    # Construcción del carnet con banner, foto y textos
    card = Image.new("RGBA", (ANCHO_CARNET, ALTO_CARNET), (255, 255, 255, 255))
    draw = ImageDraw.Draw(card)

    # Color del banner
    banner_rgb = ImageColor.getrgb(banner_hex or COLOR_MARCA)
    draw.rectangle([(0, 0), (ANCHO_CARNET, 180)], fill=banner_rgb)

    # Foto circular (usa la subida del usuario)
    photo = Image.open(photo_file).convert("RGBA")
    round_photo = make_round_photo(photo, 180)
    photo_x = (ANCHO_CARNET - 180) // 2
    photo_y = 90
    card.paste(round_photo, (photo_x, photo_y), round_photo)

    # Fuentes
    font_nombre = load_font(35)
    font_cargo = load_font(20)
    font_id = load_font(16)
    font_footer = load_font(12)

    # Nombre
    draw.text((ANCHO_CARNET / 2, 310), (nombre or NOMBRE_EMPLEADO).upper(), fill="black", font=font_nombre, anchor="mm")
    # Cargo
    draw.text((ANCHO_CARNET / 2, 350), cargo or CARGO_EMPLEADO, fill="#555555", font=font_cargo, anchor="mm")
    # Línea divisoria
    draw.line([120, 380, 280, 380], fill=COLOR_MARCA, width=3)
    # ID
    draw.text((ANCHO_CARNET / 2, 410), f"ID: {emp_id or ID_EMPLEADO}", fill="black", font=font_id, anchor="mm")
    # Footer
    draw.rectangle([0, ALTO_CARNET - 60, ANCHO_CARNET, ALTO_CARNET], fill="#f8f9fa")
    draw.text((ANCHO_CARNET / 2, ALTO_CARNET - 40), "PROPIEDAD PRIVADA - USO INTERNO", font=font_footer, fill="#adb5bd", anchor="mm")
    draw.text((ANCHO_CARNET / 2, ALTO_CARNET - 20), "Carnet Generado", font=font_footer, fill="#adb5bd", anchor="mm")
    return card

# Pregunta 9: Procesamiento en Memoria — sink sin io/tempfile
def image_to_bytes(img: Image.Image) -> bytes:
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()

# --- Panel lateral izquierdo (SIDEBAR) ---
with st.sidebar:
    st.markdown("### ⚙️ Configuración")
    # Pregunta 2: Captura de Datos Dinámicos
    nombre = st.text_input("Nombre completo", placeholder="JUAN PÉREZ")
    cargo = st.selectbox(
        "Cargo",
        [
            "Coordinador",
            "Analista",
            "Gerente",
            "Desarrollador",
            "Soporte Técnico",
            "Administrativo",
            "Otro"
        ],
        index=0
    )
    emp_id = st.text_input("Empleado ID", placeholder="EMP-0001")
    # Pregunta 4: Selector de color interactivo para el banner
    st.markdown("### 🎨 Estética")
    banner_color = st.color_picker("Color de la Marca", value="#1E88E5")
    # Pregunta 3: Carga de Fotografía
    st.markdown("### 📷 Multimedia")
    photo_file = st.file_uploader("Subir foto de perfil", type=["jpg", "jpeg", "png"])

# --- Panel central y derecho ---
col1, col2 = st.columns([1, 1])
with col1:
    st.markdown("#### Vista Previa")
    # Pregunta 5: Validación de Ejecución
    if photo_file is None:
        st.info("Sube una fotografía para generar la credencial.")
        card_img = None
        card_bytes = None
    else:
        # Pregunta 7: Sincronización de Datos
        card_img = build_card(nombre.strip(), cargo.strip(), emp_id.strip(), photo_file, banner_color)
        # Pregunta 8: Vista Previa Instantánea
        st.image(card_img, use_container_width=True)
        # Pregunta 9: Procesamiento en Memoria
        card_bytes = image_to_bytes(card_img)

with col2:
    st.markdown("#### Exportar")
    st.caption("Verifica que los datos sean correctos. La imagen se descargará en formato PNG de alta resolución.")
    # Pregunta 10: Módulo de Exportación
    if photo_file is not None and card_bytes:
        safe_name = (nombre.strip() or "empleado").replace(" ", "_")
        st.download_button(
            label="💳 Descargar Credencial",
            data=card_bytes,
            file_name=f"carnet_{safe_name}.png",
            type="primary",
            mime="image/png",
        )
        st.button("🧹 Limpiar Todo")