"""
Script para generar iconos PWA para Almacén PINFRA
Ejecutar: python scripts/generate_pwa_icons.py
"""
from PIL import Image, ImageDraw, ImageFont
import os

# Directorio de salida
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'static', 'icons')
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Tamaños de iconos requeridos para PWA
ICON_SIZES = [72, 96, 128, 144, 152, 192, 384, 512]

# Colores del tema
BG_COLOR = (26, 26, 46)  # #1a1a2e
ACCENT_COLOR = (0, 212, 255)  # #00d4ff
WHITE = (255, 255, 255)

def create_icon(size):
    """Crear un icono PWA usando el logo oficial de PINFRA"""
    # Crear imagen base transparente
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    logo_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'static', 'images', 'icono.png')
    try:
        logo = Image.open(logo_path).convert('RGBA')
    except Exception as e:
        print(f"❌ No se pudo abrir el logo oficial: {logo_path}\n{e}")
        # Fallback: fondo de color
        img = Image.new('RGBA', (size, size), BG_COLOR + (255,))
        return img

    # Redimensionar el logo para que ocupe ~80% del área
    max_logo_size = int(size * 0.8)
    logo.thumbnail((max_logo_size, max_logo_size), Image.LANCZOS)
    # Centrar el logo
    x = (size - logo.width) // 2
    y = (size - logo.height) // 2
    img.paste(logo, (x, y), logo)
    return img

def create_screenshot(width, height, is_mobile=False):
    """Crear screenshot de ejemplo"""
    img = Image.new('RGB', (width, height), BG_COLOR)
    draw = ImageDraw.Draw(img)
    
    # Header
    header_height = height // 10
    draw.rectangle([0, 0, width, header_height], fill=(30, 30, 50))
    
    # Sidebar (solo en desktop)
    if not is_mobile:
        sidebar_width = width // 5
        draw.rectangle([0, header_height, sidebar_width, height], fill=(20, 20, 35))
    
    # Contenido principal - simular cards
    content_start = width // 5 if not is_mobile else 20
    card_margin = 20
    card_height = height // 6
    
    for i in range(3):
        y = header_height + card_margin + (card_height + card_margin) * i
        draw.rounded_rectangle(
            [content_start + card_margin, y, width - card_margin, y + card_height],
            radius=10,
            fill=(40, 40, 60),
            outline=ACCENT_COLOR,
            width=1
        )
    
    # Texto "Almacén PINFRA" en header
    try:
        font_size = header_height // 2
        font = ImageFont.truetype("arial.ttf", font_size)
    except:
        font = ImageFont.load_default()
    
    draw.text(
        (content_start + card_margin, header_height // 4),
        "Almacén PINFRA",
        fill=WHITE,
        font=font
    )
    
    return img

def main():
    print("🎨 Generando iconos PWA para Almacén PINFRA...")
    print(f"📁 Directorio de salida: {OUTPUT_DIR}")
    print("-" * 50)
    
    # Generar iconos en diferentes tamaños
    for size in ICON_SIZES:
        icon = create_icon(size)
        filename = f"icon-{size}x{size}.png"
        filepath = os.path.join(OUTPUT_DIR, filename)
        icon.save(filepath, 'PNG')
        print(f"✅ Creado: {filename}")
    
    # Generar screenshots
    print("-" * 50)
    print("📸 Generando screenshots...")
    
    # Screenshot wide (desktop)
    screenshot_wide = create_screenshot(1280, 720, is_mobile=False)
    screenshot_wide.save(os.path.join(OUTPUT_DIR, 'screenshot-wide.png'), 'PNG')
    print("✅ Creado: screenshot-wide.png")
    
    # Screenshot mobile
    screenshot_mobile = create_screenshot(720, 1280, is_mobile=True)
    screenshot_mobile.save(os.path.join(OUTPUT_DIR, 'screenshot-mobile.png'), 'PNG')
    print("✅ Creado: screenshot-mobile.png")
    
    print("-" * 50)
    print("🎉 ¡Todos los iconos generados exitosamente!")
    print(f"📱 Total: {len(ICON_SIZES)} iconos + 2 screenshots")

if __name__ == '__main__':
    main()
