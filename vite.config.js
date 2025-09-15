import { defineConfig } from 'vite';

export default defineConfig({
    build: {
        manifest: true,
        outDir: './vaidyamitra/static/dist',
        rollupOptions: {
            input: {
                main: './vaidyamitra/static/src/js/main.js',
                design_system: './vaidyamitra/static/src/css/design_system.css'
            }
        }
    }
});
