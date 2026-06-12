/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        aws: {
          dark: '#232F3E',
          orange: '#FF9900',
          blue: '#007EBD',
          light: '#F2F3F3'
        }
      }
    },
  },
  plugins: [],
}
