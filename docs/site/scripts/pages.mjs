// The pages of the site, in reading order: the sidebar, the build and the check read this list. The titles come from
// the page itself.
export const app = { name: 'PBrokkR', site: 'https://forge.sims.dev.br', base: '/pbrokkr/docs/' };

export const groups = [
    { label: 'Getting started', pt: 'Primeiros passos', pages: ['guide/index', 'guide/install', 'guide/source', 'guide/first-material', 'guide/welcome', 'guide/tour', 'guide/library', 'guide/panels-and-layouts', 'guide/preferences'] },
    { label: 'Inputs', pt: 'Entradas', pages: ['inputs/index', 'inputs/seamless', 'inputs/procedural'] },
    { label: 'Maps', pt: 'Mapas', pages: ['maps/index', 'maps/simple-mode', 'maps/advanced-mode', 'maps/physical-scale'] },
    { label: 'Export', pt: 'Exportação', pages: ['export/index', 'export/profiles', 'export/files', 'export/texture-pack', 'export/forge-apps'] },
    { label: 'Parameters', pt: 'Parâmetros', pages: ['reference/params', 'params/general', 'params/input', 'params/procedural', 'params/seam', 'params/photo', 'params/physical', 'params/height', 'params/normal', 'params/ao', 'params/curvature', 'params/cavity', 'params/roughness', 'params/tone', 'params/slope', 'params/mask', 'params/pack', 'params/export', 'params/texture-pack'] },
    { label: 'MCP', pt: 'MCP', pages: ['mcp/index', 'mcp/claude', 'mcp/codex', 'mcp/cursor', 'mcp/opencode', 'mcp/antigravity', 'mcp/generic', 'mcp/tools'] },
    { label: 'Reference', pt: 'Referência', pages: ['reference/cli', 'reference/python', 'limitations'] },
];

export const pages = ['index', ...groups.flatMap((g) => g.pages)];

// What a page does not need. Everything else is an error: see knowledge/product/docs-site.md.
export const exempt = {
    // Long lists written by scripts/docs_reference.py.
    generated: ['mcp/tools', 'reference/cli'],
    // A setting per row: "How to use" instead of "Troubleshooting".
    reference: pages.filter((id) => id.startsWith('params/') || id === 'reference/params'),
    noTroubleshooting: ['index', 'guide/index', 'limitations'],
    noRelated: ['index'],
    // Pages to bring to the style. Remove each one from here when it is done.
    pending: [],
};
