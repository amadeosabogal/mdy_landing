"""Genera index-wordpress.html (un solo archivo) a partir de index.html.

Uso:  python3 tools/build-wordpress.py
Requiere macOS (usa `sips` para comprimir las imagenes).
"""
import base64, pathlib, re, subprocess, tempfile

repo = pathlib.Path(__file__).resolve().parent.parent
tmp = pathlib.Path(tempfile.mkdtemp())
server = "https://mdybpo.com/wp-content/uploads/assets/"

def jpeg(src, quality):
    out = tmp / (pathlib.Path(src).stem + ".q.jpg")
    subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", str(quality),
                    str(repo / src), "--out", str(out)], check=True, capture_output=True)
    data = out.read_bytes()
    print(f"  {src}: {(repo / src).stat().st_size // 1024} KB -> {len(data) // 1024} KB")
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
html = swap(html, 'src="hero_call_center.png"', 'src="' + jpeg("hero_call_center.png", 75) + '"')
for name in ("atencion-cliente", "ventas", "soporte-tecnico", "cobranza"):
    path = f"assets/servicio-{name}-corp.jpg"
    html = swap(html, "./" + path, jpeg(path, 78))

# 3. Igual que la version WordPress anterior: plantilla de pagina, sin CSP y sin
#    conversion al cargar (la conversion la envia la pagina de gracias).
html, n = re.subn(r'[ \t]*<meta http-equiv="Content-Security-Policy"\s+content="[^"]*"\s*/?>\n', "", html)
assert n == 1
html, n = re.subn(r"[ \t]*<!-- Event snippet for Form[^>]*-->\s*<script>\s*gtag\('event', 'conversion'.*?</script>\n", "", html, flags=re.S)
assert n == 1
html = "<?php /* Template Name: My Static Page */ ?>\n" + html

assert html.count("<?") == 1
assert not re.search(r"""["'`(](\./)?assets/|hero_call_center""", html)
(repo / "index-wordpress.html").write_text(html, encoding="utf-8")
print("index-wordpress.html:", (repo / "index-wordpress.html").stat().st_size // 1024, "KB")
