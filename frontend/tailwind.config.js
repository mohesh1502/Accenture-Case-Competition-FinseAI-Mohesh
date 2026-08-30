/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        brand: {
          50: '#f5f0ff',
          100: '#ede5ff',
          200: '#d4c4ff',
          300: '#b494ff',
          400: '#9b5fff',
          500: '#a100ff',
          600: '#8b00db',
          700: '#7400b8',
          800: '#5c0095',
          900: '#460073',
          950: '#2d004a',
        },
      },
    },
  },
  plugins: [],
}
