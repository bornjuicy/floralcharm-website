#!/usr/bin/env node
// Site check tool: reads the site files on disk and reports problems.
// No network, no dependencies beyond Node itself. It never changes any file.
//
// Usage (from the repo root):   node tools/check-site.mjs
//   --json      print the full result as JSON instead of the text report
//   --root DIR  check another folder (default: the repo root, one level above tools/)
//
// What it checks:
//   1. Broken internal links and missing files (href, src, srcset, poster, og:image, canonical)
//   2. Images without alt text (<img> with no alt attribute; alt="" is listed separately as "decorative")
//   3. Image files over 300 KB
//   4. Pages missing a <title> or meta description, and titles/descriptions used on more than one page
//   5. JSON-LD blocks that do not parse as JSON
//   6. Pages not in sitemap.xml, and sitemap entries with no page
//   7. http:// links to our own domain (should be https://)
//
// Redirect pages (meta refresh) and noindex pages are not expected to be in the
// sitemap or to have unique titles/descriptions, so checks 4 and 6 skip them.
// They still get checks 1, 2, 5 and 7, and are listed in the report.
// Exit code: 0 when nothing is found, 1 when any issue is found.

import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const args = process.argv.slice(2);
const asJson = args.includes('--json');
const rootArg = args.indexOf('--root');
const ROOT = path.resolve(
  rootArg >= 0 && args[rootArg + 1]
    ? args[rootArg + 1]
    : path.join(path.dirname(fileURLToPath(import.meta.url)), '..'),
);
const IMAGE_LIMIT = 300 * 1024;
const IMAGE_EXT = new Set(['.jpg', '.jpeg', '.png', '.webp', '.gif', '.svg', '.avif']);
const SKIP_DIRS = new Set(['.git', 'node_modules', 'tools']);

// ---------- files ----------
function walk(dir, out = []) {
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    if (e.isDirectory()) {
      if (!SKIP_DIRS.has(e.name)) walk(path.join(dir, e.name), out);
    } else out.push(path.join(dir, e.name));
  }
  return out;
}
const rel = (p) => path.relative(ROOT, p).split(path.sep).join('/');
const allFiles = walk(ROOT).map(rel).sort();
const fileSet = new Set(allFiles);
const htmlFiles = allFiles.filter((f) => f.endsWith('.html'));

let domain = '';
try { domain = fs.readFileSync(path.join(ROOT, 'CNAME'), 'utf8').trim().toLowerCase(); } catch {}
const ownHosts = domain ? [domain, 'www.' + domain.replace(/^www\./, '')] : [];

// ---------- tiny HTML helpers ----------
const decode = (s) => s.replace(/&amp;/g, '&').replace(/&quot;/g, '"').replace(/&#39;/g, "'").replace(/&lt;/g, '<').replace(/&gt;/g, '>');
function parseAttrs(tag) {
  const attrs = {};
  const body = tag.replace(/^<\s*[\w-]+/, '').replace(/\/?>$/, '');
  const re = /([^\s"'=<>\/]+)(?:\s*=\s*("([^"]*)"|'([^']*)'|([^\s"'>]+)))?/g;
  let m;
  while ((m = re.exec(body))) {
    const v = m[3] ?? m[4] ?? m[5];
    attrs[m[1].toLowerCase()] = v === undefined ? '' : decode(v);
  }
  return attrs;
}
function tags(html, name) {
  const re = new RegExp(`<${name}\\b[^>]*>`, 'gi');
  return [...html.matchAll(re)].map((m) => ({ raw: m[0], attrs: parseAttrs(m[0]), index: m.index }));
}
const lineOf = (html, index) => html.slice(0, index).split('\n').length;

// Map a URL found in a page to a file in the repo, or null when it is external.
function resolveLocal(url, fromFile) {
  let u = url.trim();
  if (!u || /^(#|mailto:|tel:|sms:|data:|javascript:|blob:|about:)/i.test(u)) return null;
  if (/^(https?:)?\/\//i.test(u)) {
    let parsed;
    try { parsed = new URL(u.startsWith('//') ? 'https:' + u : u); } catch { return null; }
    if (!ownHosts.includes(parsed.hostname.toLowerCase())) return null;
    u = parsed.pathname;
  } else if (/^[a-z][a-z0-9+.-]*:/i.test(u)) {
    return null; // other schemes (whatsapp:, etc.)
  }
  u = u.split('#')[0].split('?')[0];
  if (u === '') return null; // same-page link with only a query or hash
  try { u = decodeURI(u); } catch {}
  let target = u.startsWith('/')
    ? u.slice(1)
    : path.posix.normalize(path.posix.join(path.posix.dirname(fromFile), u));
  if (target === '.' || target === '') target = 'index.html';
  if (target.endsWith('/')) target += 'index.html';
  return target;
}
function existsOnSite(target) {
  if (fileSet.has(target)) return true;
  // GitHub Pages also serves /page as page.html and /dir as dir/index.html
  if (!path.posix.extname(target)) {
    return fileSet.has(target + '.html') || fileSet.has(target + '/index.html');
  }
  return false;
}

// ---------- checks ----------
const report = {
  root: ROOT,
  domain,
  pages: htmlFiles.length,
  files: allFiles.length,
  brokenLinks: [],
  imgNoAlt: [],
  imgEmptyAlt: [],
  bigImages: [],
  missingTitle: [],
  missingDescription: [],
  duplicateTitles: [],
  duplicateDescriptions: [],
  badJsonLd: [],
  notInSitemap: [],
  sitemapNoPage: [],
  httpOwnDomain: [],
  redirectOrNoindex: [],
};

const titles = new Map();
const descs = new Map();
const indexable = [];

for (const file of htmlFiles) {
  const raw = fs.readFileSync(path.join(ROOT, file), 'utf8');
  // Blank out comments and script bodies (keep length so line numbers stay right),
  // so text inside JavaScript is not mistaken for HTML tags.
  const blank = (s) => s.replace(/[^\n]/g, ' ');
  const html = raw
    .replace(/<!--[\s\S]*?-->/g, blank)
    .replace(/(<script\b[^>]*>)([\s\S]*?)(<\/script>)/gi, (_, a, b, c) => a + blank(b) + c);

  const metas = tags(html, 'meta');
  const robots = metas.find((m) => (m.attrs.name || '').toLowerCase() === 'robots');
  const refresh = metas.find((m) => (m.attrs['http-equiv'] || '').toLowerCase() === 'refresh');
  const isGoogleProof = /^google[0-9a-f]+\.html$/.test(file);
  const skipSeo = isGoogleProof || file === '404.html' || !!refresh || /noindex/i.test(robots?.attrs.content || '');
  if (skipSeo) report.redirectOrNoindex.push(file);
  else indexable.push(file);

  // 1. links and files
  const urls = [];
  const add = (u, t) => u && urls.push({ url: u, line: lineOf(html, t.index), tag: t.raw.slice(0, 80) });
  for (const name of ['a', 'link', 'img', 'script', 'source', 'video', 'audio', 'iframe', 'track', 'embed', 'area', 'form', 'input']) {
    for (const t of tags(html, name)) {
      const a = t.attrs;
      if (name === 'link' && /\b(preconnect|dns-prefetch)\b/i.test(a.rel || '')) continue;
      add(a.href, t); add(a.src, t); add(a.poster, t);
      if (name === 'form') add(a.action, t);
      for (const s of [a.srcset, a['data-srcset']]) {
        if (s) for (const part of s.split(',')) add(part.trim().split(/\s+/)[0], t);
      }
    }
  }
  for (const m of metas) {
    const p = (m.attrs.property || m.attrs.name || '').toLowerCase();
    if (/^(og:image|og:url|twitter:image)$/.test(p)) add(m.attrs.content, m);
  }
  const seen = new Set();
  for (const { url, line, tag } of urls) {
    const target = resolveLocal(url, file);
    if (target === null) continue;
    const key = file + '|' + url;
    if (seen.has(key)) continue;
    seen.add(key);
    if (!existsOnSite(target)) report.brokenLinks.push({ page: file, line, url, lookedFor: target, tag });
  }

  // 2. alt text
  for (const t of tags(html, 'img')) {
    const where = { page: file, line: lineOf(html, t.index), src: t.attrs.src || t.attrs['data-src'] || '(no src)' };
    if (!('alt' in t.attrs)) report.imgNoAlt.push(where);
    else if (t.attrs.alt.trim() === '') report.imgEmptyAlt.push(where);
  }

  // 4. title + description
  const tm = raw.match(/<title\b[^>]*>([\s\S]*?)<\/title>/i);
  const title = tm ? decode(tm[1]).replace(/\s+/g, ' ').trim() : '';
  const dm = metas.find((m) => (m.attrs.name || '').toLowerCase() === 'description');
  const desc = dm ? (dm.attrs.content || '').replace(/\s+/g, ' ').trim() : '';
  if (!skipSeo) {
    if (!title) report.missingTitle.push(file);
    else titles.set(title, [...(titles.get(title) || []), file]);
    if (!desc) report.missingDescription.push(file);
    else descs.set(desc, [...(descs.get(desc) || []), file]);
  }

  // 5. JSON-LD (use the raw file, not the blanked one)
  const ldRe = /<script\b[^>]*type\s*=\s*["']?application\/ld\+json["']?[^>]*>([\s\S]*?)<\/script>/gi;
  let lm;
  let n = 0;
  while ((lm = ldRe.exec(raw))) {
    n++;
    try { JSON.parse(lm[1]); } catch (e) {
      report.badJsonLd.push({ page: file, block: n, line: lineOf(raw, lm.index), error: e.message });
    }
  }

  // 7. http:// links to our own domain (anywhere in the file, JSON-LD and scripts included)
  if (ownHosts.length) {
    const hostRe = ownHosts.map((h) => h.replace(/\./g, '\\.')).join('|');
    const re = new RegExp(`http://(${hostRe})(?![\\w.-])[^\\s"'<>)]*`, 'gi');
    let hm;
    while ((hm = re.exec(raw))) report.httpOwnDomain.push({ page: file, line: lineOf(raw, hm.index), url: hm[0] });
  }
}
for (const [t, files] of titles) if (files.length > 1) report.duplicateTitles.push({ title: t, pages: files });
for (const [d, files] of descs) if (files.length > 1) report.duplicateDescriptions.push({ description: d, pages: files });

// 3. big images (every image file in the repo)
for (const f of allFiles) {
  if (!IMAGE_EXT.has(path.posix.extname(f).toLowerCase())) continue;
  const size = fs.statSync(path.join(ROOT, f)).size;
  if (size > IMAGE_LIMIT) report.bigImages.push({ file: f, kb: Math.round(size / 1024) });
}
report.bigImages.sort((a, b) => b.kb - a.kb);

// 6. sitemap
let sitemap = '';
try { sitemap = fs.readFileSync(path.join(ROOT, 'sitemap.xml'), 'utf8'); } catch {}
if (!sitemap) report.sitemapNoPage.push({ loc: '(sitemap.xml missing)', lookedFor: 'sitemap.xml' });
const locs = [...sitemap.matchAll(/<url>\s*<loc>\s*([^<\s]+)\s*<\/loc>/gi)].map((m) => decode(m[1]));
const inSitemap = new Set();
for (const loc of locs) {
  const target = resolveLocal(loc, 'index.html');
  if (target === null) { report.sitemapNoPage.push({ loc, lookedFor: '(not our domain)' }); continue; }
  const found = [target, target + '.html', target + '/index.html'].find((t) => fileSet.has(t));
  if (found) inSitemap.add(found);
  else report.sitemapNoPage.push({ loc, lookedFor: target });
}
for (const f of indexable) if (!inSitemap.has(f)) report.notInSitemap.push(f);

// ---------- output ----------
const checks = [
  ['Broken internal links / missing files', report.brokenLinks, (x) => `${x.page}:${x.line}  ${x.url}  (no file ${x.lookedFor})`],
  ['Images without alt text', report.imgNoAlt, (x) => `${x.page}:${x.line}  ${x.src}`],
  ['Images over 300 KB', report.bigImages, (x) => `${x.file}  ${x.kb} KB`],
  ['Pages missing <title>', report.missingTitle, (x) => x],
  ['Pages missing meta description', report.missingDescription, (x) => x],
  ['Titles used on more than one page', report.duplicateTitles, (x) => `"${x.title}"  on ${x.pages.join(', ')}`],
  ['Descriptions used on more than one page', report.duplicateDescriptions, (x) => `"${x.description.slice(0, 70)}..."  on ${x.pages.join(', ')}`],
  ['JSON-LD blocks that do not parse', report.badJsonLd, (x) => `${x.page}:${x.line}  block ${x.block}: ${x.error}`],
  ['Pages not in sitemap.xml', report.notInSitemap, (x) => x],
  ['Sitemap entries with no page', report.sitemapNoPage, (x) => `${x.loc}  (looked for ${x.lookedFor})`],
  ['http:// links to our own domain', report.httpOwnDomain, (x) => `${x.page}:${x.line}  ${x.url}`],
];
const total = checks.reduce((s, [, list]) => s + list.length, 0);

if (asJson) {
  console.log(JSON.stringify({ ...report, totalIssues: total }, null, 2));
} else {
  const out = [];
  out.push(`Site check: ${domain || ROOT}`);
  out.push(`${report.pages} HTML pages, ${report.files} files. ${report.redirectOrNoindex.length} redirect/noindex/proof pages skipped for title, description and sitemap checks.`);
  out.push('');
  out.push('Summary');
  for (const [name, list] of checks) out.push(`  ${String(list.length).padStart(4)}  ${name}`);
  out.push(`  ${String(total).padStart(4)}  TOTAL issues`);
  out.push(`  ${String(report.imgEmptyAlt.length).padStart(4)}  (info) images with alt="" (decorative; fine if the picture adds no meaning)`);
  for (const [name, list, fmt] of checks) {
    if (!list.length) continue;
    out.push('');
    out.push(`${name} (${list.length})`);
    for (const x of list) out.push('  - ' + fmt(x));
  }
  if (report.imgEmptyAlt.length) {
    out.push('');
    out.push(`(info) Images with alt="" (${report.imgEmptyAlt.length})`);
    for (const x of report.imgEmptyAlt) out.push(`  - ${x.page}:${x.line}  ${x.src}`);
  }
  out.push('');
  out.push(`Skipped for title/description/sitemap (${report.redirectOrNoindex.length}): ${report.redirectOrNoindex.join(', ') || 'none'}`);
  console.log(out.join('\n'));
}
process.exitCode = total ? 1 : 0;
