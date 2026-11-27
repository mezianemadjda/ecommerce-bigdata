import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

// Configuration minimale : seulement le plugin React (JSX + rechargement à chaud).
export default defineConfig({
  plugins: [react()],
});
