/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    './src/pages/**/*.{js,ts,jsx,tsx,mdx}',
    './src/components/**/*.{js,ts,jsx,tsx,mdx}',
    './src/app/**/*.{js,ts,jsx,tsx,mdx}',
  ],
  theme: {
    extend: {
      colors: {
        'cyber-black': '#0a0a0f',
        'cyber-dark': '#12121a',
        'cyber-panel': '#1a1a25',
        'cyber-cyan': '#00f0ff',
        'cyber-blue': '#0080ff',
        'cyber-purple': '#a855f7',
        'cyber-green': '#00ff88',
        'cyber-yellow': '#ffcc00',
        'cyber-red': '#ff3366',
      },
      fontFamily: {
        mono: ['JetBrains Mono', 'Fira Code', 'monospace'],
      },
      animation: {
        'spin-slow': 'spin 3s linear infinite',
        'pulse-fast': 'pulse 1s ease-in-out infinite',
        'pulse-red': 'pulse-red 1s ease-in-out infinite',
      },
      keyframes: {
        'pulse-red': {
          '0%, 100%': { opacity: '1', boxShadow: '0 0 20px rgba(255, 51, 102, 0.5)' },
          '50%': { opacity: '0.8', boxShadow: '0 0 40px rgba(255, 51, 102, 0.8)' },
        },
      },
    },
  },
  plugins: [],
}
