"""Genera index-wordpress.html (un solo archivo) a partir de index.html.

Uso:  python3 tools/build-wordpress.py
Funciona en cualquier sistema. Solo requiere Python 3.

Las imagenes no van dentro del archivo: se cargan desde el servidor de WordPress
(server, mas abajo). Para cambiar una imagen hay que volver a subirla alli con el
mismo nombre.
"""
import base64, pathlib, re

repo = pathlib.Path(__file__).resolve().parent.parent
server = "https://mdybpo.com/wp-content/uploads/assets/"

def swap(text, old, new, count=1):
    found = text.count(old)
    assert found == count, f"{old!r}: {found} (esperado {count})"
    return text.replace(old, new)

html = (repo / "index.html").read_text(encoding="utf-8")

# 1. Estilos y globo dentro del archivo
css = (repo / "assets/styles.css").read_text(encoding="utf-8").strip()
html = swap(html, '<link rel="stylesheet" href="./assets/styles.css">', f"<style>{css}</style>")
js = (repo / "assets/globe.js").read_text(encoding="utf-8")
js = swap(js, "(assets/earth.jpg)", "(" + server + "earth.jpg)")
js = swap(js, "'./assets/earth.jpg'", "'" + server + "earth.jpg'")
assert "</script" not in js
html = swap(html, '<script src="./assets/globe.js" defer></script>', f"<script>\n{js}    </script>")

# 2. Imagenes: todas por URL desde el servidor (solo el logo SVG, minusculo, va incrustado)
html = swap(html, "./assets/logo.png", server + "logo.png", 3)
svg = base64.b64encode((repo / "assets/logo-mdy-blanco.svg").read_bytes()).decode()
html = swap(html, "./assets/logo-mdy-blanco.svg", "data:image/svg+xml;base64," + svg)
# El hero se sube al servidor como JPEG (hero_call_center.jpg); el PNG del servidor es otro archivo.
html = swap(html, 'src="hero_call_center.png"', 'src="' + server + 'hero_call_center.jpg"')
for name in ("atencion-cliente", "ventas", "soporte-tecnico", "cobranza"):
    file = f"servicio-{name}-corp.jpg"
    html = swap(html, "./assets/" + file, server + file)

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
assert not re.search(r"""["'`(](\./)?assets/""", html), "quedan rutas relativas a assets/"
assert 'src="hero_call_center' not in html and "data:image/jpeg" not in html, "quedan imagenes locales o incrustadas"
(repo / "index-wordpress.html").write_text(html, encoding="utf-8")
print("index-wordpress.html:", (repo / "index-wordpress.html").stat().st_size // 1024, "KB")
