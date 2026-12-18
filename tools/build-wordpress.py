"""Genera index-wordpress.html (un solo archivo) a partir de index.html.

Uso:  python3 tools/build-wordpress.py
Funciona en cualquier sistema. Requiere Python 3 y Pillow:
    pip install -r tools/requirements.txt
"""
import base64, io, pathlib, re, sys

try:
    from PIL import Image
except ImportError:
    sys.exit("Falta Pillow. Instalarlo con:  pip install -r tools/requirements.txt")

repo = pathlib.Path(__file__).resolve().parent.parent
server = "https://mdybpo.com/wp-content/uploads/assets/"

def jpeg(src, quality):
    """Imagen como JPEG en base64. Si recomprimirla no la hace mas ligera (ya era un
    JPEG bien comprimido), se usa el archivo original tal cual."""
    path = repo / src
    original = path.read_bytes()
    buffer = io.BytesIO()
    Image.open(path).convert("RGB").save(buffer, "JPEG", quality=quality, optimize=True)
    data = buffer.getvalue()
    if path.suffix.lower() in (".jpg", ".jpeg") and len(data) >= len(original):
        data = original
    print(f"  {src}: {len(original) // 1024} KB -> {len(data) // 1024} KB")
    return "data:image/jpeg;base64," + base64.b64encode(data).decode()

def swap(text, old, new, count=1):
    found = text.count(old)
    assert found == count, f"{old!r}: {found} (esperado {count})"
    return text.replace(old, new)

html = (repo / "index.html").read_text(encoding="utf-8")

# 1. Estilos y globo dentro del archivo
css = (repo / "assets/styles.css").read_text(encoding="utf-8").strip()
html = swap(html, '<link rel="stylesheet" href="./assets/styles.css">', f"<style>{css}</style>")
js = (repo / "assets/globe.js").read_text(encoding="utf-8")
js = swap(js, "(assets/earth.jpg)", "(incrustada al final de este bloque)")
js = swap(js, "// La fotografía (500 KB) se descarga solo cuando la sección está cerca.",
              "// La fotografía se prepara solo cuando la sección está cerca.")
js = swap(js, "'./assets/earth.jpg'", "'data:image/jpeg;base64," + base64.b64encode((repo / "assets/earth.jpg").read_bytes()).decode() + "'")
assert "</script" not in js
html = swap(html, '<script src="./assets/globe.js" defer></script>', f"<script>\n{js}    </script>")

# 2. Imagenes: las que ya estan en el servidor por URL, las nuevas incrustadas
html = swap(html, "./assets/logo.png", server + "logo.png", 3)
svg = base64.b64encode((repo / "assets/logo-mdy-blanco.svg").read_bytes()).decode()
html = swap(html, "./assets/logo-mdy-blanco.svg", "data:image/svg+xml;base64," + svg)
# Calidades de Pillow (su escala no es la de sips): 90 conserva la fidelidad del hero
# (~41 dB frente al PNG) y 85 deja las imagenes de servicios casi iguales a sus originales.
html = swap(html, 'src="hero_call_center.png"', 'src="' + jpeg("hero_call_center.png", 90) + '"')
for name in ("atencion-cliente", "ventas", "soporte-tecnico", "cobranza"):
    path = f"assets/servicio-{name}-corp.jpg"
    html = swap(html, "./" + path, jpeg(path, 85))

# 3. Igual que la version WordPress anterior: plantilla de pagina.
#    index.html no lleva CSP (va como cabecera del servidor, ver README).
#    La conversion de Google Ads solo se envia desde gracias.html, nunca desde
#    la landing: ni index.html ni index-wordpress.html pueden contenerla.
assert "Content-Security-Policy" not in html, "la CSP va como cabecera del servidor, no en el HTML (ver README)"
assert "'conversion'" not in html, "la landing no puede enviar la conversion de Google Ads: va solo en gracias.html (ver README)"
gracias = (repo / "gracias.html").read_text(encoding="utf-8")
assert gracias.count("'conversion'") == 1, "gracias.html debe enviar la conversion una sola vez"
assert 'name="robots" content="noindex' in gracias, "gracias.html debe llevar noindex"
assert "cdn.tailwindcss.com" not in gracias and "onerror" not in gracias
html = "<?php /* Template Name: My Static Page */ ?>\n" + html

assert html.count("<?") == 1
assert not re.search(r"""["'`(](\./)?assets/|hero_call_center""", html)
(repo / "index-wordpress.html").write_text(html, encoding="utf-8")
print("index-wordpress.html:", (repo / "index-wordpress.html").stat().st_size // 1024, "KB")
