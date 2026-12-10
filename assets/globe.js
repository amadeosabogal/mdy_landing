/*
 * Globo terráqueo 3D de la sección "Presencia y capacidad operativa".
 * WebGL sin librerías: una esfera calculada por píxel con una fotografía real de la Tierra
 * (assets/earth.jpg). Si WebGL no está disponible, se queda el mapa estático.
 */
(() => {
    const root = document.getElementById('globe');
    if (!root) return;

    const canvas = root.querySelector('canvas');
    const fallback = root.querySelector('[data-globe-fallback]');
    const hint = document.getElementById('globe-hint');
    const markers = [...root.querySelectorAll('[data-lat]')];
    const rad = (deg) => deg * Math.PI / 180;

    const RADIUS = 0.9;                       // el margen restante es para la atmósfera
    const HOME = { lon: -100, lat: 18 };      // vista inicial: centrada en México (Perú queda al borde)
    const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

    const vertexSource = `
        attribute vec2 position;
        void main() { gl_Position = vec4(position, 0.0, 1.0); }`;

    const fragmentSource = `
        precision highp float;
        uniform sampler2D map;
        uniform float size, lon, lat, radius;
        const float PI = 3.14159265359;

        void main() {
            vec2 p = (gl_FragCoord.xy / size * 2.0 - 1.0) / radius;
            float r = length(p);
            float pixel = 2.0 / (size * radius);

            // Halo de la atmósfera alrededor del planeta
            float halo = (1.0 - smoothstep(1.0, 1.0 / radius, r)) * 0.55;
            halo *= halo * 1.6;
            vec4 sky = vec4(vec3(0.42, 0.68, 0.98) * halo, halo);
            if (r > 1.0 + pixel) { gl_FragColor = sky; return; }

            vec3 n = vec3(p, sqrt(max(0.0, 1.0 - r * r)));

            // De coordenadas de pantalla a latitud y longitud
            vec3 a = vec3(n.x, n.y * cos(lat) + n.z * sin(lat), -n.y * sin(lat) + n.z * cos(lat));
            vec3 e = vec3(a.x * cos(lon) + a.z * sin(lon), a.y, -a.x * sin(lon) + a.z * cos(lon));
            vec2 uv = vec2(atan(e.x, e.z) / (2.0 * PI) + 0.5, 0.5 - asin(clamp(e.y, -1.0, 1.0)) / PI);

            vec3 color = pow(texture2D(map, uv).rgb, vec3(0.76)) * 1.14;

            // Luz suave desde arriba a la izquierda y borde azulado
            float light = max(dot(n, normalize(vec3(-0.45, 0.4, 0.8))), 0.0);
            color *= 0.55 + 0.7 * light;
            color = mix(color, vec3(0.45, 0.70, 1.0), pow(1.0 - n.z, 3.0) * 0.75);

            float edge = 1.0 - smoothstep(1.0 - pixel, 1.0 + pixel, r);
            gl_FragColor = mix(sky, vec4(color, 1.0), edge);
        }`;

    function createRenderer(image) {
        const gl = canvas.getContext('webgl', { premultipliedAlpha: true, antialias: false });
        if (!gl) return null;

        const compile = (type, source) => {
            const shader = gl.createShader(type);
            gl.shaderSource(shader, source);
            gl.compileShader(shader);
            return gl.getShaderParameter(shader, gl.COMPILE_STATUS) ? shader : null;
        };
        const vertex = compile(gl.VERTEX_SHADER, vertexSource);
        const fragment = compile(gl.FRAGMENT_SHADER, fragmentSource);
        if (!vertex || !fragment) return null;

        const program = gl.createProgram();
        gl.attachShader(program, vertex);
        gl.attachShader(program, fragment);
        gl.linkProgram(program);
        if (!gl.getProgramParameter(program, gl.LINK_STATUS)) return null;
        gl.useProgram(program);

        gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
        gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
        const position = gl.getAttribLocation(program, 'position');
        gl.enableVertexAttribArray(position);
        gl.vertexAttribPointer(position, 2, gl.FLOAT, false, 0, 0);

        gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
        gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, image);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.REPEAT);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);

        const uniform = (name) => gl.getUniformLocation(program, name);
        const uniforms = { size: uniform('size'), lon: uniform('lon'), lat: uniform('lat') };
        gl.uniform1f(uniform('radius'), RADIUS);

        return (lon, lat) => {
            const size = Math.round(canvas.clientWidth * Math.min(window.devicePixelRatio || 1, 2));
            if (!size) return;
            if (canvas.width !== size) canvas.width = canvas.height = size;
            gl.viewport(0, 0, size, size);
            gl.uniform1f(uniforms.size, size);
            gl.uniform1f(uniforms.lon, rad(lon));
            gl.uniform1f(uniforms.lat, rad(lat));
            gl.drawArrays(gl.TRIANGLES, 0, 3);
        };
    }

    // En pantallas táctiles no hay puntero: tocar el punto muestra u oculta su nombre.
    markers.forEach((marker) => {
        if (marker.hasAttribute('data-hover')) marker.addEventListener('click', () => marker.classList.toggle('is-open'));
    });

    // Coloca cada etiqueta sobre su punto del planeta y la oculta cuando queda detrás.
    function placeMarkers(lon, lat) {
        markers.forEach((marker) => {
            const phi = rad(Number(marker.dataset.lat));
            const lambda = rad(Number(marker.dataset.lon) - lon);
            const x = Math.cos(phi) * Math.sin(lambda);
            const z = Math.cos(phi) * Math.cos(lambda);
            const y = Math.sin(phi) * Math.cos(rad(lat)) - z * Math.sin(rad(lat));
            const depth = Math.sin(phi) * Math.sin(rad(lat)) + z * Math.cos(rad(lat));
            marker.style.left = `${50 + x * RADIUS * 50}%`;
            marker.style.top = `${50 - y * RADIUS * 50}%`;
            marker.style.opacity = depth > 0.2 ? '1' : '0';
            marker.style.pointerEvents = depth > 0.2 ? '' : 'none';
        });
    }

    function start(image) {
        const render = createRenderer(image);
        if (!render) return;

        fallback.classList.add('hidden');
        canvas.classList.remove('opacity-0');
        hint.classList.remove('opacity-0');

        let view = { ...HOME };
        let drag = null;
        let releasedAt = -Infinity;
        let visible = false;
        let frame = 0;
        const born = performance.now();

        const draw = () => {
            render(view.lon, view.lat);
            placeMarkers(view.lon, view.lat);
        };

        const tick = (now) => {
            // Vaivén lento sobre América; tras arrastrar, espera y regresa suavemente.
            if (!drag && now - releasedAt > 3000) {
                const sway = reducedMotion ? 0 : Math.sin((now - born) / 4200) * 8;
                const delta = ((HOME.lon + sway - view.lon + 540) % 360) - 180;
                view.lon += delta * 0.03;
                view.lat += (HOME.lat - view.lat) * 0.03;
            }
            draw();
            frame = visible ? requestAnimationFrame(tick) : 0;
        };

        // Solo se anima mientras el globo está en pantalla.
        new IntersectionObserver((entries) => {
            visible = entries[0].isIntersecting;
            if (visible && !frame) frame = requestAnimationFrame(tick);
        }).observe(root);

        canvas.addEventListener('pointerdown', (e) => {
            drag = { x: e.clientX, y: e.clientY, lon: view.lon, lat: view.lat };
            canvas.setPointerCapture(e.pointerId);
            canvas.style.cursor = 'grabbing';
        });
        canvas.addEventListener('pointermove', (e) => {
            if (!drag) return;
            const degreesPerPixel = 180 / canvas.clientWidth;
            view.lon = drag.lon - (e.clientX - drag.x) * degreesPerPixel;
            view.lat = Math.max(-60, Math.min(60, drag.lat + (e.clientY - drag.y) * degreesPerPixel));
        });
        const release = () => {
            if (!drag) return;
            drag = null;
            releasedAt = performance.now();
            canvas.style.cursor = 'grab';
        };
        canvas.addEventListener('pointerup', release);
        canvas.addEventListener('pointercancel', release);

        window.addEventListener('resize', draw);
        draw();
    }

    // La fotografía (500 KB) se descarga solo cuando la sección está cerca.
    const loader = new IntersectionObserver((entries) => {
        if (!entries[0].isIntersecting) return;
        loader.disconnect();
        const image = new Image();
        image.onload = () => start(image);
        image.src = './assets/earth.jpg';
    }, { rootMargin: '600px' });
    loader.observe(root);
})();
