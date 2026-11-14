#!/usr/bin/env node
// Mechanical checkpoint storage for the native-Codex security-audit Skill.
// This program NEVER spawns agents, judges vulnerabilities or validates a native trace.
import fs from 'node:fs/promises';
import {createReadStream, constants} from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import crypto from 'node:crypto';
import {fileURLToPath} from 'node:url';

const version = '1';
const packageRoot = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const roles = new Set(['inventory', 'finder', 'investigator', 'verifier']);
const budgetKeys = ['max_inventory_batches', 'max_waves', 'max_investigations', 'max_map_source_bytes'];
const text = (p) => fs.readFile(p, 'utf8');
const sha = (s) => crypto.createHash('sha256').update(s).digest('hex');
const fail = (message) => {throw new Error(message);};
const inside = (root, p) => p === root || (p.startsWith(root + path.sep));
const clean = (v, label) => {
  if (typeof v !== 'string' || !v || /[\t\r\n\x00-\x1f]/.test(v)) fail('invalid ' + label);
  return v;
};
const argumentsOf = (args) => {
  const opts = {};
  for (let i = 0; i < args.length; i += 2) {
    if (!/^--[a-z-]+$/.test(args[i]) || i + 1 >= args.length) fail('expected --option value');
    const key = args[i].slice(2).replaceAll('-', '_');
    if (Object.hasOwn(opts, key)) fail('duplicate --' + key);
    opts[key] = clean(args[i + 1], key);
  }
  return opts;
};
const only = (o, allowed) => {
  for (const key of Object.keys(o)) if (!allowed.includes(key)) fail('unexpected --' + key);
};
const absolute = (v) => {
  clean(v, 'path');
  const expanded = v === '~' ? os.homedir() : v.startsWith('~/') ? path.join(os.homedir(), v.slice(2)) : v;
  if (!path.isAbsolute(expanded) || expanded.split(/[\\/]/).includes('..')) fail('path must be absolute, without traversal: ' + v);
  return path.resolve(expanded);
};
const safeSegments = async (p) => {
  const resolved = path.resolve(p);
  let current = path.parse(resolved).root;
  const rest = resolved.slice(current.length).split(path.sep).filter(Boolean);
  for (const part of rest) {
    current = path.join(current, part);
    try {
      const st = await fs.lstat(current);
      if (st.isSymbolicLink()) fail('symlink not allowed: ' + current);
    } catch (e) {if (e.code !== 'ENOENT') throw e;}
  }
};
const exists = async (p) => {try {await fs.lstat(p); return true;} catch (e) {if (e.code === 'ENOENT') return false; throw e;}};
const preflightWrite = async (dest) => {
  let parent = path.dirname(dest);
  while (!await exists(parent)) {
    const next = path.dirname(parent);
    if (next === parent) fail('no writable parent');
    parent = next;
  }
  await fs.access(parent, constants.W_OK | constants.X_OK);
};
const safeDestination = async (p, target) => {
  if (inside(target, p) || inside(packageRoot, p)) fail('output inside TARGET or installed plugin');
  await safeSegments(p);
};
const toRel = (p) => p.split(path.sep).join('/');
const scopeOf = async (target, value) => {
  const raw = clean(value, 'scope');
  if (raw.split(/[\\/]/).includes('..')) fail('scope traversal forbidden');
  const resolved = path.resolve(target, raw);
  if (!inside(target, resolved)) fail('scope outside target');
  await safeSegments(resolved);
  const stat = await fs.lstat(resolved);
  if (!stat.isDirectory() && !stat.isFile()) fail('scope must be file or directory');
  return toRel(path.relative(target, resolved)) || '.';
};
const readTable = async (p, header) => {
  const s = await text(p);
  if (!s.startsWith(header + '\n')) fail('invalid table header: ' + path.basename(p));
  return s.trimEnd().split('\n').slice(1).filter(Boolean).map(x => x.split('\t'));
};
const parseRun = async (dir) => {
  const rows = (await text(path.join(dir, 'run.txt'))).trimEnd().split('\n');
  const v = {};
  for (const r of rows) {
    const m = /^([a-z_]+)=(.*)$/.exec(r);
    if (!m || Object.hasOwn(v, m[1])) fail('damaged run.txt');
    v[m[1]] = m[2];
  }
  if (v.version !== version || v.mode !== 'full' || !v.target || !v.scope || !v.snapshot) fail('incompatible checkpoint format');
  for (const k of budgetKeys) if (!/^[1-9]\d*$/.test(v[k] || '')) fail('invalid saved budget ' + k);
  return v;
};
const encodeRun = (v) => Object.entries(v).map(([k, val]) => k + '=' + clean(String(val), k)).join('\n') + '\n';
const atomicWrite = async (dest, data, fresh = false) => {
  if (fresh && await exists(dest)) fail('file already exists: ' + dest);
  await safeSegments(dest);
  const tmp = dest + '.tmp-' + crypto.randomUUID();
  const handle = await fs.open(tmp, 'wx', 0o600);
  try {
    await handle.writeFile(data, 'utf8');
    await handle.sync();
  } finally {await handle.close();}
  try {
    if (await text(tmp) !== data) fail('checkpoint readback failed');
    if (fresh && await exists(dest)) fail('concurrent result already exists');
    await fs.rename(tmp, dest);
    if (await text(dest) !== data) fail('checkpoint final readback failed');
  } finally {await fs.rm(tmp, {force: true});}
};
const scan = async (target, scope) => {
  const list = [];
  const walk = async (p) => {
    const st = await fs.lstat(p);
    if (st.isSymbolicLink()) fail('source symlink inside scope: ' + p);
    if (st.isDirectory()) {
      const names = (await fs.readdir(p)).sort();
      for (const name of names) if (name !== '.git') await walk(path.join(p, name));
      return;
    }
    if (!st.isFile()) fail('unsupported source entry: ' + p);
    const relative = toRel(path.relative(target, p));
    clean(relative, 'source path');
    if (relative.includes('\t')) fail('TSV source path');
    const hash = crypto.createHash('sha256');
    let bytes = 0, lines = 0, last = 10;
    for await (const chunk of createReadStream(p)) {
      hash.update(chunk); bytes += chunk.length;
      for (const b of chunk) if (b === 10) lines++;
      if (chunk.length) last = chunk[chunk.length - 1];
    }
    if (bytes && last !== 10) lines++;
    list.push([relative, hash.digest('hex'), String(bytes), String(lines)].join('\t'));
  };
  await walk(path.resolve(target, scope));
  list.sort();
  const manifest = 'path\tsha256\tbytes\tlines\n' + list.join('\n') + (list.length ? '\n' : '');
  return {manifest, digest: sha(manifest)};
};
const readTasks = async (dir) => {
  const rows = await readTable(path.join(dir, 'tasks.tsv'), 'event\tid\trole_or_attempt\tassignment\tparent\twave');
  const tasks = new Map(), starts = [];
  for (const row of rows) {
    if (row.length !== 6) fail('invalid tasks.tsv row');
    const [event, id, role, assignment, parent, wave] = row;
    if (event === 'TASK') {
      if (tasks.has(id) || !roles.has(role) || !new RegExp('^' + role + '-[0-9]{4,}(?:-p[0-9]+)?$').test(id)) fail('invalid or duplicate task id ' + id);
      tasks.set(id, {id, role, assignment, parent, wave});
    } else if (event === 'START') {
      if (!tasks.has(id) || role !== '-' || assignment !== '-' || parent !== '-' || (wave !== '-' && !/^[1-9]\d*$/.test(wave))) fail('invalid task attempt');
      starts.push({id, wave: wave === '-' ? tasks.get(id).wave : wave});
    } else fail('unknown task event');
  }
  return {rows, tasks, starts};
};
const taskLine = (t) => ['TASK', t.id, t.role, t.assignment, t.parent, t.wave].join('\t');
const startLine = (id, wave) => ['START', id, '-', '-', '-', wave].join('\t');
const writeTasks = async (dir, rows) => atomicWrite(path.join(dir, 'tasks.tsv'), 'event\tid\trole_or_attempt\tassignment\tparent\twave\n' + rows.map(r => r.join('\t')).join('\n') + (rows.length ? '\n' : ''));
const assignmentOf = (value, sources) => {
  const m = /^(file|range|anchor):(.+?)(?::(\d+)(?:-(\d+))?)?$/.exec(value);
  if (!m) fail('invalid assignment');
  const [, kind, file, from, end] = m;
  if (file.startsWith('/') || file.includes('\\') || file.split('/').some(p => p === '.' || p === '..') || /[\t\r\n|]/.test(file)) fail('invalid assignment path');
  const source = sources.get(file);
  if (!source) fail('assignment file absent from source snapshot: ' + file);
  if (kind === 'file' && from) fail('file assignment cannot specify lines');
  if (kind !== 'file' && (!from || (kind === 'range' && !end) || (kind === 'anchor' && end))) fail('missing assignment coordinates');
  const first = from ? Number(from) : 1;
  const last = end ? Number(end) : Number(source[3]);
  if (!Number.isSafeInteger(first) || !Number.isSafeInteger(last) || first < 1 || last < first || last > Number(source[3])) fail('assignment line outside source');
  return {kind, file, first, last, eof: Number(source[3])};
};
const sourceIndex = async (dir) => {
  const rows = await readTable(path.join(dir, 'sources.tsv'), 'path\tsha256\tbytes\tlines');
  return new Map(rows.map(row => {
    if (row.length !== 4 || !/^[0-9a-f]{64}$/.test(row[1]) || !/^\d+$/.test(row[3])) fail('damaged source manifest');
    return [row[0], row];
  }));
};
const checkSnapshot = async (dir, v) => {
  const stored = await text(path.join(dir, 'sources.tsv'));
  if (sha(stored) !== v.snapshot) fail('saved source manifest damaged');
  const now = await scan(v.target, v.scope);
  if (now.digest !== v.snapshot || now.manifest !== stored) fail('TARGET/SCOPE sources changed; start a new audit');
};
const resultPath = (dir, id) => path.join(dir, 'results', id + '.done.txt');
const resultLines = (content) => {
  if (!content || content.includes('\r') || content.includes('\0') || content.startsWith('{') || content.includes('' + '\x60\x60\x60')) fail('invalid result encoding');
  const lines = content.trimEnd().split('\n');
  if (lines.some(x => !x)) fail('blank result record');
  return lines;
};
const validateResult = (task, content, sources) => {
  const lines = resultLines(content);
  if (lines.some(x => x.startsWith('BLOCKED:'))) fail('blocked agent result is not an accepted checkpoint');
  if (task.role === 'inventory') {
    const a = assignmentOf(task.assignment, sources);
    if (a.kind === 'anchor') fail('Inventory requires a file or range');
    if (lines[0] !== 'F\t' + a.file) fail('Inventory must start with assigned F');
    const last = lines.at(-1);
    const more = /^MORE\t(.+):(\d+)$/.exec(last);
    if (more) {
      if (more[1] !== a.file || +more[2] < a.first || +more[2] > a.last || +more[2] >= a.eof) fail('invalid MORE cursor');
    } else if (last !== 'END' || a.last !== a.eof) fail('END requires source EOF; otherwise MORE');
    if (lines.slice(1, -1).some(x => !/^(E|B|L)\t/.test(x))) fail('invalid Inventory records');
    if (!more && lines.some(x => x.startsWith('L\t'))) fail('L forbids END');
    return {complete: true, cursor: more ? +more[2] : null, file: a.file};
  }
  if (task.role === 'finder') {
    const limit = lines.some(x => x.startsWith('LIMIT '));
    const done = lines.at(-1) === 'DONE';
    if (done && limit) fail('Finder DONE conflicts with LIMIT');
    if (!lines.some(x => /^(FINDING SEC-|REVIEW S|LIMIT |NO_FINDINGS$)/.test(x))) fail('Finder has no accepted records');
    if (lines.some(x => x === 'DONE' && !done)) fail('DONE must be final');
    return {complete: done, cursor: null};
  }
  if (!/^STATUS (suspected|not_issue|needs_context|confirmed|false_positive|needs_verification)$/.test(lines[0])) fail('invalid review status');
  if (!lines.some(x => x.startsWith('WHY '))) fail('missing WHY');
  if (task.role === 'investigator' && !/^STATUS (suspected|not_issue|needs_context)$/.test(lines[0])) fail('invalid Investigator status');
  if (task.role === 'verifier' && !/^STATUS (confirmed|false_positive|needs_verification)$/.test(lines[0])) fail('invalid Verifier status');
  if (lines[0] === 'STATUS confirmed' && !/^SEVERITY (critical|high|medium|low)$/.test(lines[1] || '')) fail('confirmed requires severity');
  if (lines[0] !== 'STATUS confirmed' && lines.some(x => x.startsWith('SEVERITY '))) fail('unexpected severity');
  return {complete: true, cursor: null};
};
const checkResults = async (dir, tasks, sources) => {
  const all = await fs.readdir(path.join(dir, 'results'));
  const complete = new Set(), partial = new Map(), content = new Map();
  for (const file of all) {
    if (file.includes('.tmp-')) continue;
    const m = /^((?:inventory|finder|investigator|verifier)-\d{4,}(?:-p\d+)?)(\.done|\.partial-\d{4})\.txt$/.exec(file);
    if (!m || !tasks.has(m[1])) fail('orphan/unknown checkpoint result: ' + file);
    const p = path.join(dir, 'results', file);
    if (!(await fs.lstat(p)).isFile()) fail('non-file result: ' + file);
    const data = await text(p);
    const v = validateResult(tasks.get(m[1]), data, sources);
    if (m[2] === '.done') {
      if (!v.complete || complete.has(m[1])) fail('invalid final result');
      complete.add(m[1]); content.set(m[1], data);
    } else {
      if (tasks.get(m[1]).role !== 'finder' || v.complete) fail('invalid partial result');
      partial.set(m[1], (partial.get(m[1]) || 0) + 1);
    }
  }
  return {complete, partial, content};
};
const load = async (dir, target, scope, compare = true) => {
  await safeSegments(dir);
  for (const file of ['run.txt','sources.tsv','tasks.tsv','history-events.tsv','history-seed.txt','ids.tsv']) await safeSegments(path.join(dir,file));
  await safeSegments(path.join(dir,'results'));
  const run = await parseRun(dir);
  if (target && await fs.realpath(absolute(target)) !== run.target) fail('TARGET does not match saved run');
  if (scope && await scopeOf(run.target, scope) !== run.scope) fail('SCOPE does not match saved run');
  await safeDestination(dir, run.target);
  if (compare) await checkSnapshot(dir, run);
  const sources = await sourceIndex(dir);
  const registry = await readTable(path.join(dir,'ids.tsv'),'kind\tid\tkey_sha256');
  const taken = new Set(), known = new Set();
  for (const [kind,id,key] of registry) {
    if (!['S','B','C'].includes(kind) || !new RegExp('^' + kind + '\\d{4,}$').test(id) || !/^[a-f0-9]{64}$/.test(key) || taken.has(id) || known.has(kind + key)) fail('damaged IDs registry');
    taken.add(id);known.add(kind + key);
  }
  const taskData = await readTasks(dir);
  const results = await checkResults(dir, taskData.tasks, sources);
  return {run, sources, ...taskData, results};
};
const historyKey = (k, sources, requireCurrent = true) => {
  const m = /^([^:\s]+):([1-9]\d*) (SEC-0(?:0[1-9]|[1-6]\d|7[0-4]))$/.exec(k);
  if (!m || m[1].startsWith('/') || m[1].split('/').some(x => x === '.' || x === '..') || (requireCurrent && (!sources.has(m[1]) || Number(m[2]) > Number(sources.get(m[1])[3])))) fail('invalid finding history key');
  return k;
};
const historyRows = (s, sources) => s.split('\n').filter(Boolean).map(x => historyKey(x, sources, false));
const syncHistory = async (dir, state) => {
  const {run, sources, tasks, results} = state;
  if (run.scan_mode === 'none') return;
  const seed = historyRows(await text(path.join(dir, 'history-seed.txt')), sources);
  const events = await readTable(path.join(dir, 'history-events.tsv'), 'task_id\tkey\toutcome\tidentity');
  const rows = new Set(seed);
  if (run.scan_mode === 'IncrementalScan' && await exists(run.findings_file)) {
    for (const key of historyRows(await text(run.findings_file), sources)) rows.add(key);
  }
  for (const row of events) {
    if (row.length !== 4 || !results.complete.has(row[0])) fail('history event lacks accepted result');
    const task = tasks.get(row[0]);
    const raw = results.content.get(row[0]);
    if (!['confirmed','false_positive','not_issue'].includes(row[2]) || raw.split('\n')[0] !== 'STATUS ' + row[2] || (row[2] === 'not_issue' ? task.role !== 'investigator' : task.role !== 'verifier')) fail('event incompatible with accepted review');
    rows.add(historyKey(row[1], sources));
  }
  const destination = run.findings_file;
  await safeDestination(destination, run.target);
  await fs.mkdir(path.dirname(destination), {recursive: true, mode: 0o700});
  await atomicWrite(destination, [...rows].join('\n') + (rows.size ? '\n' : ''));
};
const outputStatus = async (dir, state) => {
  const {run, tasks, starts, results, sources} = state;
  const launched = (role) => starts.filter(x => tasks.get(x.id).role === role).length;
  const waves = new Set(starts.filter(x => tasks.get(x.id).role === 'finder').map(x => x.wave)).size;
  const events = await readTable(path.join(dir, 'history-events.tsv'), 'task_id\tkey\toutcome\tidentity');
  const confirms = new Set(events.filter(r => r[2] === 'confirmed').map(r => r[3]));
  const decisionTasks = new Set(events.map(r => r[0]));
  console.log('CHECKPOINT ' + dir);
  console.log('TARGET ' + run.target + ' SCOPE ' + run.scope);
  console.log('BUDGET inventory=' + launched('inventory') + '/' + run.max_inventory_batches + ' waves=' + waves + '/' + run.max_waves + ' investigations=' + launched('investigator') + '/' + run.max_investigations);
  console.log('CONFIRMED_UNIQUE ' + confirms.size);
  for (const t of tasks.values()) {
    let status = results.complete.has(t.id) ? 'done' : results.partial.has(t.id) ? 'partial-pending' : 'pending';
    if (t.parent !== '-' && !results.complete.has(t.parent)) status = 'waiting-parent';
    if (results.complete.has(t.id) && t.role === 'inventory') {
      const v = validateResult(t, results.content.get(t.id), sources);
      if (v.cursor != null) {
        const children = [...tasks.values()].filter(x => x.parent === t.id && x.role === 'inventory');
        if (children.length !== 1) fail('Inventory MORE has no unique planned continuation: ' + t.id);
      }
    }
    console.log('TASK ' + t.id + ' ' + t.role + ' ' + status + ' ' + t.assignment + ' parent=' + t.parent + ' wave=' + t.wave);
    if (results.complete.has(t.id) && !decisionTasks.has(t.id) && /^(STATUS (not_issue|confirmed|false_positive))$/.test(results.content.get(t.id).split('\n')[0])) console.log('NEEDS_DECISION ' + t.id);
  }
};
async function main() {
  const [command, ...arg] = process.argv.slice(2);
  const o = argumentsOf(arg);
  if (command === 'init') {
    only(o, ['target','scope','dir','scan_mode','findings_file','goal','count','type','hypothesis', ...budgetKeys]);
    const target = await fs.realpath(absolute(o.target));
    if (!(await fs.stat(target)).isDirectory()) fail('TARGET must be directory');
    const scope = await scopeOf(target, o.scope || '.');
    const projectKey = sha(target);
    const defaultDir = path.join(os.homedir(), '.security-auditor', 'checkpoints', projectKey, crypto.randomUUID());
    const dir = o.dir ? absolute(o.dir) : defaultDir;
    await safeDestination(dir, target);
    if (await exists(dir)) fail('checkpoint run directory already exists');
    await preflightWrite(dir);
    const scanMode = o.scan_mode || 'none';
    if (!['none','FullScan','IncrementalScan'].includes(scanMode)) fail('invalid SCAN_MODE');
    const findings = o.findings_file ? absolute(o.findings_file) : path.join(os.homedir(), '.security-auditor', 'findings', projectKey, 'findings.txt');
    if (scanMode !== 'none') {await safeDestination(findings, target); await preflightWrite(findings);}
    const snapshot = await scan(target, scope);
    const budgets = {};
    for (const k of budgetKeys) {
      const n = o[k] || ({max_inventory_batches:'8',max_waves:'4',max_investigations:'12',max_map_source_bytes:'8192'})[k];
      if (!/^[1-9]\d*$/.test(n)) fail('invalid budget ' + k);
      budgets[k] = n;
    }
    const run = {version, mode:'full', target, scope, snapshot:snapshot.digest, scan_mode:scanMode,
      findings_file:scanMode === 'none' ? '-' : findings, goal:o.goal || 'none',
      count:o.count || '-', type:o.type || '-', hypothesis:o.hypothesis || '-', ...budgets};
    if (!['none','count','type','hypothesis'].includes(run.goal)) fail('invalid GOAL');
    if (run.goal === 'count' && !/^[1-9]\d*$/.test(run.count)) fail('COUNT required for GOAL=count');
    let seed = '';
    if (scanMode === 'IncrementalScan') {
      if (!await exists(findings)) fail('IncrementalScan needs existing findings history');
      seed = await text(findings); historyRows(seed, new Map((snapshot.manifest.trimEnd().split('\n').slice(1)).map(s => {const r = s.split('\t');return [r[0],r];})));
    }
    await fs.mkdir(path.dirname(dir), {recursive:true,mode:0o700});
    await fs.mkdir(dir, {mode:0o700});
    await fs.mkdir(path.join(dir, 'results'), {mode:0o700});
    await atomicWrite(path.join(dir,'sources.tsv'), snapshot.manifest, true);
    await atomicWrite(path.join(dir,'tasks.tsv'),'event\tid\trole_or_attempt\tassignment\tparent\twave\n',true);
    await atomicWrite(path.join(dir,'history-events.tsv'),'task_id\tkey\toutcome\tidentity\n',true);
    await atomicWrite(path.join(dir,'history-seed.txt'), seed, true);
    await atomicWrite(path.join(dir,'ids.tsv'), 'kind\tid\tkey_sha256\n', true);
    if (scanMode === 'FullScan') {
      await fs.mkdir(path.dirname(findings), {recursive:true,mode:0o700});
      await atomicWrite(findings, '');
    }
    await atomicWrite(path.join(dir,'run.txt'), encodeRun(run), true); // final initialization marker
    console.log('CHECKPOINT ' + dir);
    return;
  }
  if (!o.dir) fail('missing --dir');
  const dir = absolute(o.dir);
  if (command === 'resume' || command === 'status') {
    only(o, ['dir','target','scope','mode','scan_mode','goal','count','type','hypothesis',...budgetKeys]);
    const s = await load(dir, o.target, o.scope);
    if (command === 'resume' && (!o.target || !o.scope)) fail('RESUME requires explicit TARGET and SCOPE');
    for (const key of ['mode','scan_mode','goal','count','type','hypothesis']) if (o[key] && o[key] !== s.run[key]) fail('incompatible ' + key);
    const changed = {};
    for (const k of budgetKeys) if (o[k] && o[k] !== s.run[k]) {
      if (!/^[1-9]\d*$/.test(o[k]) || Number(o[k]) < Number(s.run[k])) fail('budget can only be increased explicitly');
      changed[k] = o[k];
    }
    if (Object.keys(changed).length) {
      if (command === 'status') fail('budget changes require resume');
      Object.assign(s.run, changed);
      await atomicWrite(path.join(dir,'run.txt'), encodeRun(s.run));
    }
    if (command === 'resume') await syncHistory(dir, s);
    await outputStatus(dir,s);
    return;
  }
  const s = await load(dir);
  if (command === 'identity') {
    only(o,['dir','kind','key']);
    if (!['S','B','C'].includes(o.kind)) fail('invalid identity kind');
    const digest = sha(clean(o.key,'identity key'));
    const rows = await readTable(path.join(dir,'ids.tsv'),'kind\tid\tkey_sha256');
    if (rows.some(r => r.length !== 3 || !/^[SBC]\d{4,}$/.test(r[1]) || !/^[a-f0-9]{64}$/.test(r[2]))) fail('damaged identity registry');
    let hit = rows.find(r => r[0] === o.kind && r[2] === digest);
    if (!hit) {
      const next = 1 + Math.max(0,...rows.filter(r => r[0] === o.kind).map(r => Number(r[1].slice(1))));
      hit = [o.kind, o.kind + String(next).padStart(4,'0'), digest];
      rows.push(hit);
      await atomicWrite(path.join(dir,'ids.tsv'),'kind\tid\tkey_sha256\n'+rows.map(r=>r.join('\t')).join('\n')+'\n');
    }
    console.log('IDENTITY ' + hit[1]);
    return;
  }
  if (command === 'plan') {
    only(o, ['dir','id','role','assignment','parent','wave']);
    const task = {id:clean(o.id,'id'),role:clean(o.role,'role'),assignment:clean(o.assignment,'assignment'),
      parent:o.parent || '-',wave:o.wave || '-'};
    if (!roles.has(task.role) || !new RegExp('^' + task.role + '-[0-9]{4,}(?:-p[0-9]+)?$').test(task.id)) fail('invalid task identity');
    const spec = assignmentOf(task.assignment,s.sources);
    if (['inventory','finder'].includes(task.role) && spec.kind === 'anchor') fail('Map task needs FILE/RANGE');
    if (['investigator','verifier'].includes(task.role) && spec.kind !== 'anchor') fail('review task needs anchor');
    if (task.parent !== '-' && !s.tasks.has(task.parent)) fail('unknown parent task');
    if (task.role === 'finder' && (!/^[1-9]\d*$/.test(task.wave) || Number(task.wave) > Number(s.run.max_waves))) fail('invalid Finder wave');
    if (task.role !== 'finder' && task.wave !== '-') fail('wave applies to Finder only');
    if (s.tasks.has(task.id)) {
      if (taskLine(s.tasks.get(task.id)) !== taskLine(task)) fail('task id changed assignment');
    } else {
      s.rows.push(taskLine(task).split('\t'));
      await writeTasks(dir,s.rows);
    }
    console.log('PLANNED ' + task.id);
    return;
  }
  if (command === 'start') {
    only(o,['dir','id','wave']);
    const t = s.tasks.get(o.id);
    if (o.wave && t && t.role !== 'finder') fail('wave override applies to Finder only');
    if (!t || s.results.complete.has(o.id)) fail('unknown or completed task');
    if (t.parent !== '-' && !s.results.complete.has(t.parent)) fail('parent not completed');
    const used = s.starts.filter(x => s.tasks.get(x.id).role === t.role).length;
    if (t.role === 'inventory' && used >= Number(s.run.max_inventory_batches)) fail('MAX_INVENTORY_BATCHES exhausted');
    if (t.role === 'investigator' && used >= Number(s.run.max_investigations)) fail('MAX_INVESTIGATIONS exhausted');
    if (t.role === 'finder') {
      const wave = o.wave || t.wave;
      if (!/^[1-9]\d*$/.test(wave) || Number(wave) < Number(t.wave) || Number(wave) > Number(s.run.max_waves)) fail('invalid Finder wave');
      const starts = s.starts.filter(x => s.tasks.get(x.id).role === 'finder');
      if (starts.filter(x => x.wave === wave).length >= 2) fail('two Finder tasks already started in wave');
    }
    s.rows.push(startLine(o.id, t.role === 'finder' ? (o.wave || t.wave) : '-').split('\t'));
    await writeTasks(dir,s.rows); // durable budget debit BEFORE native spawn
    console.log('STARTED ' + o.id);
    return;
  }
  if (command === 'accept') {
    only(o,['dir','id','input','validated','next_id','next_assignment']);
    const t=s.tasks.get(o.id);
    if (!t || s.results.complete.has(o.id) || !s.starts.some(x => x.id === o.id)) fail('task not started or already complete');
    if (o.validated !== (['inventory','finder'].includes(t.role) ? 'native-trace' : 'source-evidence')) fail('Root must explicitly attest independent evidence validation');
    const input=absolute(o.input);
    if (inside(s.run.target,input) || inside(packageRoot,input)) fail('raw result must be outside TARGET/plugin');
    await safeSegments(input);
    const data=await text(input);
    const v=validateResult(t,data,s.sources);
    if (t.role==='inventory' && v.cursor != null) {
      if (!o.next_id || !o.next_assignment) fail('MORE requires durable continuation task');
      const next=assignmentOf(o.next_assignment,s.sources);
      if (next.kind !== 'range' || next.file !== v.file || next.first !== v.cursor+1) fail('continuation must start at MORE+1');
      const child={id:o.next_id,role:'inventory',assignment:o.next_assignment,parent:o.id,wave:'-'};
      if (!/^inventory-\d{4,}(?:-p\d+)?$/.test(child.id)) fail('invalid continuation task ID');
      if (s.tasks.has(child.id)) {
        if (taskLine(s.tasks.get(child.id)) !== taskLine(child)) fail('continuation assignment conflict');
      } else {
        s.rows.push(taskLine(child).split('\t'));
        await writeTasks(dir,s.rows); // before final file; parent dependency guards crash
      }
    } else if (o.next_id || o.next_assignment) fail('unexpected continuation');
    let dest = resultPath(dir,o.id);
    if (!v.complete) {
      const n=(s.results.partial.get(o.id)||0)+1;
      dest=path.join(dir,'results',o.id+'.partial-'+String(n).padStart(4,'0')+'.txt');
    }
    await atomicWrite(dest,data,true);
    console.log((v.complete ? 'ACCEPTED ' : 'ACCEPTED_PARTIAL ') + o.id);
    return;
  }
  if (command === 'decision') {
    only(o,['dir','id','key','outcome','identity']);
    const t=s.tasks.get(o.id);
    if (!t || !s.results.complete.has(o.id)) fail('decision requires completed accepted role');
    const result=s.results.content.get(o.id);
    const allowed={confirmed:'verifier',false_positive:'verifier',not_issue:'investigator'};
    if (!Object.hasOwn(allowed,o.outcome) || allowed[o.outcome]!==t.role || !result.startsWith('STATUS '+o.outcome+'\n')) fail('decision/status mismatch');
    const key=historyKey(o.key,s.sources);
    const identity=clean(o.identity || '-', 'identity');
    if (o.outcome==='confirmed' && identity==='-') fail('confirmation requires stable Root root-cause identity');
    const rows=await readTable(path.join(dir,'history-events.tsv'),'task_id\tkey\toutcome\tidentity');
    const line=[o.id,key,o.outcome,identity];
    const existing=rows.find(r=>r[0]===o.id);
    if (existing) {if(existing.join('\t')!==line.join('\t')) fail('decision conflict for task');}
    else {
      rows.push(line);
      await atomicWrite(path.join(dir,'history-events.tsv'),'task_id\tkey\toutcome\tidentity\n'+rows.map(r=>r.join('\t')).join('\n')+'\n');
    }
    await syncHistory(dir,s);
    console.log('DECISION ' + o.id);
    return;
  }
  fail('commands: init, identity, plan, start, accept, decision, resume, status');
}
main().catch(e => {console.error('CHECKPOINT_BLOCKED: ' + e.message);process.exitCode=1;});
