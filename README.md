# Landing MDY México

Landing page de MDY México (Contact Center & BPO): diseño claro, formulario en la portada y globo terráqueo en 3D en la sección de presencia. Teléfono de contacto: México.

## Qué se despliega en WordPress

Dos archivos: **`index-wordpress.html`** (la landing) y **`gracias.html`** (la página de confirmación tras enviar el formulario). La landing lleva dentro los estilos y el código del globo; todas sus imágenes, incluida la textura del globo, se cargan por URL desde `mdybpo.com/wp-content/uploads/assets/` (el único recurso incrustado es el logo SVG del encabezado, minúsculo). `gracias.html` también enlaza a recursos de `mdybpo.com`.

`index-wordpress.html` es una plantilla de página (`Template Name: My Static Page`, primera línea del archivo). `gracias.html` es HTML completo sin cabecera de WordPress: confirmar con quien publica si va como archivo estático del servidor o como plantilla de página.

La conversión de Google Ads se envía solo desde `gracias.html` (ver «Confirmación de envío y conversión»).

## Archivos

| Archivo | Para qué sirve |
|---|---|
| `index.html` | Versión de trabajo. Aquí se hacen los cambios. |
| `index-wordpress.html` | Se genera a partir de `index.html`. No editar a mano. |
| `gracias.html` | Página de confirmación. Es el único sitio que envía la conversión de Google Ads. Se publica tal cual; el build solo la comprueba. |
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

3. Regenerar el archivo de WordPress (cualquier sistema; solo requiere Python 3):

   ```bash
   python3 tools/build-wordpress.py
   ```

Si el script se detiene con un `AssertionError`, es que cambió alguna imagen o referencia que él espera encontrar: hay que actualizarlo.

## Dependencias externas

La página necesita conexión a:

- `mdybpo.com/wp-content/uploads/assets/`: videos, logo, certificaciones, logo de Wimprove, mapa de respaldo, la foto del globo (`earth.jpg`), la imagen de portada (`hero_call_center.jpg`) y las 4 imágenes de servicios (`servicio-*-corp.jpg`). Van enlazadas por URL, no incrustadas: para cambiar una hay que subirla de nuevo con el mismo nombre.
- Pipedrive (formulario de contacto).
- Google Fonts, Font Awesome (cdnjs) y flagcdn (banderas).

## Confirmación de envío y conversión

Al enviar el formulario, Pipedrive redirige a **`gracias.html`**, publicada en el servidor. Esa página muestra «Mensaje enviado» y envía la conversión de Google Ads (única vez en todo el proyecto). La landing no envía ninguna conversión: el build falla si `'conversion'` aparece en `index.html`, y también si falta (o se repite) en `gracias.html` o si pierde el `noindex`.

**Configuración necesaria en Pipedrive** (al publicar): en el formulario, la redirección tras el envío debe ser la dirección pública de `gracias.html`.

**Pendiente al publicar:** en `gracias.html` hay dos enlaces marcados `PENDIENTE` (el logo y «Volver al inicio») que hoy apuntan a `https://mdybpo.com/`; sustituirlos por la dirección de la landing.

Cosas a tener en cuenta:

- La página lleva `noindex, nofollow` para que no aparezca en buscadores. Aun así, cada vez que se abre, o se recarga, cuenta una conversión: no abrirla a mano en producción.
- Si el contenedor `GTM-TMQCBXQF` tiene disparadores ligados a la dirección de la página de gracias, comprobar que la ruta de la nueva coincide y que no se cuenta la conversión dos veces (aquí ya la envía la propia página).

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
- La conversión de Google Ads solo se envía desde `gracias.html`. Abrir la landing no cuenta nada; **abrir `gracias.html` sí cuenta una conversión real**.
- El globo no carga si se abre `index.html` con doble clic (el navegador bloquea la textura); se ve el mapa de respaldo. Usar un servidor local o `index-wordpress.html`.
- Después de publicar, hacer un envío de prueba del formulario y confirmar que llega a `gracias.html` con el mensaje «Mensaje enviado».

## Créditos

La textura de la Tierra (`assets/earth.jpg`) procede del repositorio de [three.js](https://github.com/mrdoob/three.js) y está basada en imágenes de la NASA.
