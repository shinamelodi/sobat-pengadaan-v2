import { defineConfig } from 'astro/config';
import sitemap from '@astrojs/sitemap';

export default defineConfig({
  site: 'https://sobatpengadaan.id',
  integrations: [sitemap()],
  build: { inlineStylesheets: 'always' },
  markdown: { gfm: true, smartypants: false },
});
