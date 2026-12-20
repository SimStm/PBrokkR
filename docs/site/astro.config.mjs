import { defineConfig } from 'astro/config';
import starlight from '@astrojs/starlight';

export default defineConfig({
    site: 'https://forge.sims.dev.br',
    base: '/pbrokkr/docs/',
    integrations: [starlight({
        title: 'PBrokkR', favicon: '/brand/pbrokkr-icon.png',
        defaultLocale: 'root',
        locales: { root: { label: 'English', lang: 'en' }, 'pt-br': { label: 'Português', lang: 'pt-BR' } },
        sidebar: [
            { slug: '' },
            ...[
                ['guide','Guide','Guia'], ['inputs','Inputs','Entradas'], ['maps','Maps','Mapas'],
                ['export','Export','Exportação'], ['mcp','MCP','MCP'], ['reference','Reference','Referência']
            ].map(([directory,label,pt]) => ({ label, translations: { 'pt-BR': pt }, items: [{ autogenerate: { directory } }] })),
            { slug: 'limitations' }
        ]
    })]
});
