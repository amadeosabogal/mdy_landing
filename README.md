# Landing MDY México

Landing page de MDY México (Contact Center & BPO): diseño claro, formulario en la portada y globo terráqueo en 3D en la sección de presencia. Teléfono de contacto: México.

## Qué se despliega en WordPress

Solo **`index-wordpress.html`**. Es un archivo autocontenido: lleva dentro los estilos, el globo con su textura y las imágenes que no están en el servidor.

Es una plantilla de página (`Template Name: My Static Page`, primera línea del archivo).

## Archivos

| Archivo | Para qué sirve |
|---|---|
| `index.html` | Versión de trabajo. Aquí se hacen los cambios. |
| `index-wordpress.html` | Se genera a partir de `index.html`. No editar a mano. |
| `gracias.html` | Página de agradecimiento. Envía la conversión de Google Ads. |
| `styles/input.css`, `tailwind.config.js` | Origen de los estilos (Tailwind 3). |
| `assets/styles.css` | Estilos compilados que usa `index.html`. |
| `assets/globe.js`, `assets/earth.jpg` | Globo 3D (WebGL sin librerías) y su textura. |
| `tools/build-wordpress.py` | Genera `index-wordpress.html`. |
| `template-static.html` | Diseño anterior; la landing actual no lo usa. |

## Cómo hacer cambios

1. Editar `index.html`.
2. Si se agregaron o cambiaron clases de Tailwind, recompilar los estilos:

   ```bash
   npx tailwindcss@3.4.17 -i styles/input.css -o assets/styles.css --minify
   ```

3. Regenerar el archivo de WordPress (requiere macOS):

   ```bash
   python3 tools/build-wordpress.py
   ```

Si el script se detiene con un `AssertionError`, es que cambió alguna imagen o referencia que él espera encontrar: hay que actualizarlo.

## Dependencias externas

La página necesita conexión a:

- `mdybpo.com/wp-content/uploads/assets/`: videos, logo, certificaciones, logo de Wimprove y mapa de respaldo.
- Pipedrive (formulario de contacto).
- Google Fonts, Font Awesome (cdnjs) y flagcdn (banderas).

## Antes de probar

- Las etiquetas de Google (`GTM-TMQCBXQF`, `AW-16896924390`) son reales: abrir la página registra visitas.
- `index.html` además **envía una conversión de Google Ads en cada carga**. `index-wordpress.html` no; allí la conversión la envía `gracias.html`. No publicar `index.html`.
- El globo no carga si se abre `index.html` con doble clic (el navegador bloquea la textura); se ve el mapa de respaldo. Usar un servidor local o `index-wordpress.html`.
- Después de publicar, hacer un envío de prueba del formulario y confirmar que llega a la página de gracias.

## Créditos

La textura de la Tierra (`assets/earth.jpg`) procede del repositorio de [three.js](https://github.com/mrdoob/three.js) y está basada en imágenes de la NASA.
