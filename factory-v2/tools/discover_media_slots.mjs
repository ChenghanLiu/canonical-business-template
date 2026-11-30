// Parse explicit Vue props and imports, never arbitrary DOM or business names.
import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { parse as parseSfc } from '../starter/frontend/node_modules/@vue/compiler-sfc/dist/compiler-sfc.esm-browser.js';
import { baseParse } from '../starter/frontend/node_modules/@vue/compiler-dom/dist/compiler-dom.esm-bundler.js';
import ts from '../starter/frontend/node_modules/typescript/lib/typescript.js';

const factory = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const frontend = path.resolve(process.argv[2]);
const supported = {
  ProductHero: 'src/components/ui/ProductHero.vue', EntityImage: 'src/components/ui/EntityImage.vue',
  HeroSection: 'src/compositions/HeroSection.vue', EntityCard: 'src/compositions/EntityCard.vue',
  ProductLanding: 'src/compositions/ProductLanding.vue', MediaBrowse: 'src/compositions/MediaBrowse.vue'
};
const heroes = [], entities = [], unsupported = [];
async function scan(folder) {
  for (const entry of await fs.readdir(folder, { withFileTypes: true })) {
    const file = path.join(folder, entry.name);
    if (entry.isDirectory()) { await scan(file); continue; }
    if (!entry.name.endsWith('.vue')) continue;
    const { descriptor, errors } = parseSfc(await fs.readFile(file, 'utf8'));
    if (errors.length) throw new Error('Invalid Vue source: ' + file);
    const imports = {};
    for (const block of [descriptor.script, descriptor.scriptSetup].filter(Boolean)) {
      const ast = ts.createSourceFile(file + '.ts', block.content, ts.ScriptTarget.Latest, true);
      for (const statement of ast.statements) {
        if (!ts.isImportDeclaration(statement) || !statement.importClause?.name) continue;
        const value = statement.moduleSpecifier.text;
        const resolved = value.startsWith('@/') ? path.join(frontend, 'src', value.slice(2)) :
          value.startsWith('.') ? path.resolve(path.dirname(file), value) : undefined;
        if (resolved) imports[statement.importClause.name.text] = resolved;
      }
    }
    function visit(node) {
      if (node.type === 1) {
        const name = Object.keys(supported).find(key => imports[node.tag] === path.join(frontend, supported[key]));
        const attribute = key => node.props.find(prop => prop.type === 6 && prop.name === key)?.value?.content;
        const prop = key => node.props.some(p => p.type === 6 && p.name === key ||
          p.type === 7 && p.name === 'bind' && p.arg?.isStatic && p.arg.content === key);
        const fileName = path.relative(frontend, file);
        const slot = attribute('media-slot'), type = attribute('entity-type');
        if (slot && ['ProductHero', 'HeroSection', 'ProductLanding'].includes(name)) {
          heroes.push({ key: slot, component: name, file: fileName, occupied: prop('image') || prop('media') });
        }
        if (type && ['EntityImage', 'EntityCard', 'ProductLanding', 'MediaBrowse'].includes(name) &&
          (name !== 'EntityImage' || prop('entity-id'))) {
          entities.push({ type, component: name, file: fileName, occupied: prop('media') });
        }
        if ((slot || type) && !name) unsupported.push({ file: fileName, tag: node.tag });
      }
      for (const child of node.children || []) visit(child);
    }
    if (descriptor.template) visit(baseParse(descriptor.template.content));
  }
}
// Require the data bridge, not identical page wording/style. Runtime proves forwarding.
for (const name of ['src/presentation/entity-media.ts', 'src/presentation/hero-media.ts']) {
  const actual = await fs.readFile(path.join(frontend, name));
  const expected = await fs.readFile(path.join(factory, 'starter/frontend', name));
  if (!actual.equals(expected)) throw new Error('UNSUPPORTED modified/missing slot bridge: ' + name);
}
await scan(path.join(frontend, 'src'));
console.log(JSON.stringify({ heroes, entities, unsupported }));
