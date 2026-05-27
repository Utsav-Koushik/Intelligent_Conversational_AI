/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        darkBg: '#090d16',
        panelBg: 'rgba(17, 24, 39, 0.65)',
        neonBlue: '#3b82f6',
        neonPurple: '#8b5cf6',
        neonGreen: '#10b981',
      },
      fontFamily: {
        sans: ['Outfit', 'sans-serif'],
      },
    },
  },
  plugins: [],
}
