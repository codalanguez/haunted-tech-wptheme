// Run from the theme root before deploying the WordPress defaults.
const assert = require('node:assert/strict');
const {readFileSync} = require('node:fs');
const read = file => readFileSync(file, 'utf8');
const front = read('templates/front-page.html');
const footer = read('parts/footer.html');
const theme = read('functions.php');
const render = read('inc/render-callbacks.php');
const suite = 'https://codemonkeyarts.com/mechape-author-suite/';
const lab = 'https://codemonkeyarts.com/';

assert.equal(front.split(suite).length, 2, 'Expected one Suite announcement');
assert.ok(front.includes('wp:haunted-tech/gallery ') && front.indexOf(suite) > front.indexOf('wp:haunted-tech/gallery '));
assert.doesNotMatch(front, /wp:haunted-tech\/lab\b/);
assert.doesNotMatch(footer, /wp:haunted-tech\/(mechape|monkii)-modal/);
assert.match(footer, /wp:haunted-tech\/site-footer/);
assert.ok(theme.includes("esc_url('" + lab + "')"), 'Fallback navigation should point to the Lab');
assert.ok(render.slice(render.indexOf('function ht_render_linktree(')).includes("'" + lab + "'"));
assert.doesNotMatch(theme + render, /href=["'](?:https?:\/\/codalanguez\.com)?\/go\/payhip/);
console.log('Author Suite, footer and Lab links passed.');
