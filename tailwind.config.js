// Estilos de index.html. Despues de cambiar clases en el HTML, volver a compilar:
// npx tailwindcss@3.4.17 -i styles/input.css -o assets/styles.css --minify
module.exports = {
    content: ['./index.html'],
    theme: {
        extend: {
            colors: {
                'mdy-green': '#247C42',
                'mdy-green-dark': '#1C6234',
                'mdy-mint': '#7CC896',
                'mdy-night': '#11231b',
                'mdy-ink': '#141b21',
                'mdy-mist': '#f4f7f5',
            },
            fontFamily: {
                sans: ['"Instrument Sans"', 'system-ui', 'sans-serif'],
                heading: ['"Instrument Sans"', 'system-ui', 'sans-serif'],
            },
        },
    },
};
