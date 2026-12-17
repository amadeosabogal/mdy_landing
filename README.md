# Landing MDY México

Landing page de MDY México (Contact Center & BPO): diseño claro, formulario en la portada y globo terráqueo en 3D en la sección de presencia. Teléfono de contacto: México.

## Qué se despliega en WordPress

Solo **`index-wordpress.html`**. Es un archivo autocontenido: lleva dentro los estilos, el globo con su textura y las imágenes que no están en el servidor.

Es una plantilla de página (`Template Name: My Static Page`, primera línea del archivo).

No hay página de gracias aparte: la confirmación de envío vive dentro de la propia landing (ver «Confirmación de envío y conversión»).

## Archivos

| Archivo | Para qué sirve |
|---|---|
| `index.html` | Versión de trabajo. Aquí se hacen los cambios. |
| `index-wordpress.html` | Se genera a partir de `index.html`. No editar a mano. |
| `styles/input.css`, `tailwind.config.js` | Origen de los estilos (Tailwind 3). |
| `assets/styles.css` | Estilos compilados que usa `index.html`. |
| `assets/globe.js`, `assets/earth.jpg` | Globo 3D (WebGL sin librerías) y su textura. |
| `tools/build-wordpress.py` | Genera `index-wordpress.html`. |

## Cómo hacer cambios

1. Editar `index.html`.
2. Si se agregaron o cambiaron clases de Tailwind, recompilar los estilos:

   ```bash
   npx tailwindcss@3.4.17 -i styles/input.css -o assets/styles.css --minify
   ```

3. Regenerar el archivo de WordPress (cualquier sistema; requiere Python 3 y Pillow, `pip install -r tools/requirements.txt`):

   ```bash
   python3 tools/build-wordpress.py
   ```

Si el script se detiene con un `AssertionError`, es que cambió alguna imagen o referencia que él espera encontrar: hay que actualizarlo.

## Dependencias externas

La página necesita conexión a:

- `mdybpo.com/wp-content/uploads/assets/`: videos, logo, certificaciones, logo de Wimprove y mapa de respaldo.
- Pipedrive (formulario de contacto).
- Google Fonts, Font Awesome (cdnjs) y flagcdn (banderas).

## Confirmación de envío y conversión

Al enviar el formulario, Pipedrive redirige a la propia landing con `?gracias=1`. Entonces la página (en `index.html`, bloque «Confirmación de envío»):

1. muestra el mensaje «Mensaje enviado» (la capa `#thanks`; «Volver al inicio» o `Esc` la cierran),
2. envía la conversión de Google Ads (única vez en todo el proyecto),
3. quita `?gracias` de la dirección, para que recargar la página no repita la conversión.

**Configuración necesaria en Pipedrive** (al publicar): en el formulario, la redirección tras el envío debe ser `<dirección de la landing>?gracias=1`.

Cosas a validar con quien administra Google Ads y Tag Manager:

- Si el contenedor `GTM-TMQCBXQF` tiene disparadores que dependan de la dirección de la antigua página de gracias (por ejemplo «la ruta contiene gracias»), ya no coincidirán: ahora la dirección es la de la landing más `?gracias=1`.
- Quien abra la landing con `?gracias=1` a mano (o desde un favorito) cuenta una conversión, igual que antes ocurría al abrir la página de gracias directamente.

## Seguridad: política de contenido (CSP)

La página publicada **no lleva CSP**, ni `index.html` ni `index-wordpress.html`. Una CSP en `<meta>` no admite `frame-ancestors`, solo cubre lo que viene después de ella y en WordPress puede romper scripts del tema o de los plugins. Si se quiere una, debe enviarse como **cabecera HTTP desde el servidor**. El build falla si aparece una en `index.html`.

Política de partida, basada en lo que la página pide al cargar (**borrador sin probar**; si el contenedor de Google Tag Manager carga más herramientas, hay que añadir sus dominios, y el tema de WordPress puede pedir otros):

```text
default-src 'self';
script-src 'self' 'unsafe-inline' https://www.googletagmanager.com https://www.google-analytics.com https://googleads.g.doubleclick.net https://webforms.pipedrive.com;
connect-src 'self' https://www.google-analytics.com https://analytics.google.com https://www.google.com https://ad.doubleclick.net https://stats.g.doubleclick.net https://webforms.pipedrive.com;
style-src 'self' 'unsafe-inline' https://fonts.googleapis.com https://cdnjs.cloudflare.com;
font-src 'self' https://fonts.gstatic.com https://cdnjs.cloudflare.com;
img-src 'self' data: https:;
frame-src https://webforms.pipedrive.com https://www.googletagmanager.com;
media-src 'self' https://mdybpo.com;
object-src 'none'; base-uri 'self'; frame-ancestors 'self'
```

Cómo aplicarla sin riesgo:

1. Activarla primero como `Content-Security-Policy-Report-Only`: el navegador avisa de lo que bloquearía, sin bloquear nada.
2. Abrir la landing y hacer un envío de prueba del formulario; revisar la consola del navegador.
3. Añadir lo que falte.
4. Pasar a `Content-Security-Policy` cuando no queden avisos.

En Apache se hace con una línea `Header set ...` en el `.htaccess` o en la configuración del sitio; si no hay acceso, un plugin de cabeceras de seguridad de WordPress también sirve.

Mientras exista `unsafe-inline` y Google Tag Manager pueda cargar scripts, la CSP reduce el riesgo pero no lo elimina.

## Antes de probar

- Las etiquetas de Google (`GTM-TMQCBXQF`, `AW-16896924390`) son reales: abrir la página registra visitas.
- La conversión de Google Ads solo se envía cuando la dirección lleva `?gracias=1` (ver «Confirmación de envío y conversión»). Abrir la landing normal no cuenta nada; el build falla si la conversión aparece fuera de ese bloque.
- El globo no carga si se abre `index.html` con doble clic (el navegador bloquea la textura); se ve el mapa de respaldo. Usar un servidor local o `index-wordpress.html`.
- Después de publicar, hacer un envío de prueba del formulario y confirmar que vuelve a la landing con el mensaje «Mensaje enviado».

## Créditos

La textura de la Tierra (`assets/earth.jpg`) procede del repositorio de [three.js](https://github.com/mrdoob/three.js) y está basada en imágenes de la NASA.
