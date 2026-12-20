import fs from 'node:fs';
import path from 'node:path';

// Keep the original Markdown paths so the Python reference generator remains authoritative.
for (const lang of ['', 'pt-BR']) {
    for (const group of ['', 'guide', 'inputs', 'maps', 'export', 'reference', 'mcp']) {
        const source = path.join('.', lang, group);
        const dest = path.join('src/content/docs', lang.toLowerCase(), group);
        fs.mkdirSync(dest, { recursive: true });
        for (const file of fs.readdirSync(source).filter(f => f.endsWith('.md'))) {
            const raw = fs.readFileSync(path.join(source, file), 'utf8');
            const heading = raw.match(/^# (.+)$/m);
            if (!heading) throw Error(file);
            const body = raw.replace(heading[0], '')
                .replace(/^::: code-group\s*$/gm, '')
                .replace(/^::: (tip|warning|danger|info) (.+)$/gm, '**$2**')
                .replace(/^:::\s*$/gm, '')
                .replace(/^(```\w+) \[(.+)\]$/gm, '**$2**\n\n$1')
                .replace(/\]\(\/(?!\/)([^)]*)\)/g, (_, url) => {
                    const [slug, anchor] = url.replace(/^pt-BR\//, 'pt-br/').split('#');
                    return '](/pbrokkr/docs/' + slug + (slug && !slug.endsWith('/') && !slug.includes('.') ? '/' : '') +
                        (anchor ? '#' + anchor : '') + ')';
                });
            fs.writeFileSync(path.join(dest, file), '---\ntitle: ' + JSON.stringify(heading[1]) + '\n---\n' + body);
        }
    }
}
