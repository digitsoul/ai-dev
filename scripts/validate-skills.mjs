#!/usr/bin/env node
// Validates the skills in this repo so they stay portable across Claude Code,
// Antigravity, Codex, and other agentskills.io-compatible harnesses.
// Usage: node scripts/validate-skills.mjs   (exits non-zero on any error)
import { existsSync, readdirSync, readFileSync, statSync } from 'node:fs';
import { dirname, join, relative, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const skillsDir = join(root, 'skills');
const errors = [];
const err = (file, msg) => errors.push(`${relative(root, file)}: ${msg}`);

// Terms that only exist in one harness. They may appear only on a line that
// names the harness ("Antigravity") or inside a table whose header names it.
const HARNESS_TERMS = [
  /<artifact_dir>/,
  /generative_ui/,
  /`self` subagent/,
  /`research` subagent/,
  /`browser` subagent/,
  /\bsend_message\b/,
  /\breplace_file_content\b/,
  /\bwrite_to_file\b/,
  /\bgoogle_(search|browse)\b/,
  /\bUserFacing\b/,
];
// Terms that should never appear (stale paths/tools with no mapping).
const BANNED_TERMS = [/BROWSER_HOST_FACTS/, /get_skill_resources/, /~\/\.gemini\/skills/, /agy-wt/];

function parseFrontmatter(text) {
  const m = text.match(/^---\r?\n([\s\S]*?)\r?\n---\r?\n/);
  if (!m) return null;
  const data = {};
  for (const line of m[1].split(/\r?\n/)) {
    const kv = line.match(/^([A-Za-z][\w-]*):\s*(.*)$/);
    if (!kv) continue;
    let v = kv[2].trim();
    if ((v.startsWith("'") && v.endsWith("'")) || (v.startsWith('"') && v.endsWith('"'))) v = v.slice(1, -1);
    data[kv[1]] = v;
  }
  return data;
}

function walk(dir) {
  return readdirSync(dir).flatMap((f) => {
    const p = join(dir, f);
    return statSync(p).isDirectory() ? walk(p) : [p];
  });
}

function checkLinks(file, text) {
  const prose = text.replace(/^\s*```[\s\S]*?^\s*```/gm, ''); // ignore fenced code
  for (const [, target] of prose.matchAll(/\]\(([^)\s]+)\)/g)) {
    if (/^(https?:|mailto:|#)/.test(target) || target.includes('<')) continue;
    const path = target.split('#')[0];
    if (path && !existsSync(resolve(dirname(file), path))) err(file, `broken relative link: ${target}`);
  }
}

function checkHarnessTerms(file, text) {
  let tableNamesHarness = false;
  let inFence = false;
  text.split(/\r?\n/).forEach((line, i) => {
    if (/^\s*```/.test(line)) inFence = !inFence;
    const isTableRow = /^\s*\|/.test(line);
    if (!isTableRow) tableNamesHarness = false;
    else if (/^\s*\|\s*:?-{3,}/.test(line)) {
      // separator row: keep header state
    } else if (!tableNamesHarness && /Antigravity/.test(line)) tableNamesHarness = true;
    for (const re of BANNED_TERMS) if (re.test(line)) err(file, `line ${i + 1}: banned term ${re}`);
    if (/Antigravity/.test(line) || (isTableRow && tableNamesHarness)) return;
    for (const re of HARNESS_TERMS) {
      if (re.test(line)) err(file, `line ${i + 1}: harness-specific term ${re} without an "Antigravity" label or mapping table`);
    }
  });
}

const skillNames = readdirSync(skillsDir).filter((d) => statSync(join(skillsDir, d)).isDirectory());
for (const name of skillNames) {
  const skillFile = join(skillsDir, name, 'SKILL.md');
  if (!existsSync(skillFile)) {
    err(join(skillsDir, name), 'missing SKILL.md');
    continue;
  }
  const fm = parseFrontmatter(readFileSync(skillFile, 'utf8'));
  if (!fm) err(skillFile, 'missing YAML frontmatter');
  else {
    if (!fm.name) err(skillFile, 'frontmatter missing "name"');
    else if (fm.name !== name) err(skillFile, `name "${fm.name}" does not match folder "${name}"`);
    if (fm.name && !/^[a-z0-9]+(-[a-z0-9]+)*$/.test(fm.name)) err(skillFile, 'name must be lowercase kebab-case');
    if (fm.name && fm.name.length > 64) err(skillFile, 'name longer than 64 chars');
    if (!fm.description) err(skillFile, 'frontmatter missing "description"');
    else if (fm.description.length > 1024) err(skillFile, `description is ${fm.description.length} chars (max 1024)`);
  }
  for (const f of walk(join(skillsDir, name)).filter((p) => p.endsWith('.md'))) {
    const text = readFileSync(f, 'utf8');
    checkLinks(f, text);
    checkHarnessTerms(f, text);
  }
}

const readmePath = join(root, 'README.md');
const readme = readFileSync(readmePath, 'utf8');
for (const name of skillNames) {
  if (!readme.includes(`(./skills/${name}/SKILL.md)`)) err(readmePath, `catalog is missing skill "${name}"`);
}
checkLinks(readmePath, readme);

for (const manifest of ['.claude-plugin/plugin.json', '.claude-plugin/marketplace.json']) {
  try {
    JSON.parse(readFileSync(join(root, manifest), 'utf8'));
  } catch (e) {
    err(join(root, manifest), `invalid JSON: ${e.message}`);
  }
}

if (errors.length) {
  console.error(`✗ ${errors.length} problem(s):\n  ${errors.join('\n  ')}`);
  process.exit(1);
}
console.log(`✓ ${skillNames.length} skills valid`);
