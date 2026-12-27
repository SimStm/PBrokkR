import { defineConfig } from 'astro/config';
import starlight from '@astrojs/starlight';
import { app, groups } from './scripts/pages.mjs';

// The sidebar follows scripts/pages.mjs; the text of each link is the title of the page.
const slug = (id) => id.replace(/(^|\/)index$/, '');

export default defineConfig({
    site: app.site,
    base: app.base,
    trailingSlash: 'always',
    integrations: [starlight({
        title: app.name, favicon: '/brand/pbrokkr-icon.png',
        customCss: ['./src/styles/docs.css'],
        defaultLocale: 'root',
        locales: { root: { label: 'English', lang: 'en' }, 'pt-br': { label: 'Português', lang: 'pt-BR' } },
        sidebar: [
            { slug: '' },
            ...groups.map((g) => ({
                label: g.label, translations: { 'pt-BR': g.pt }, collapsed: g.label === 'Parameters', items: g.pages.map((id) => ({ slug: slug(id) })),
            })),
        ],
    })],
});
