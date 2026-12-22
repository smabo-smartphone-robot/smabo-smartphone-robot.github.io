import { test } from 'node:test';
import assert from 'node:assert/strict';
import { existsSync } from 'node:fs';
import { load } from './load.mjs';

const { NODES, EDGES, collect, ancestorsOf } = load('roadmap').roadmap;
const ids = new Set(NODES.map((n) => n.id));

test('every arrow joins two boxes that exist', () => {
  for (const e of EDGES) {
    assert.ok(ids.has(e.from), `unknown box ${e.from}`);
    assert.ok(ids.has(e.to), `unknown box ${e.to}`);
  }
});

test('box ids are unique', () => {
  assert.equal(ids.size, NODES.length);
});

test('no box comes before itself (no loop in the arrows)', () => {
  for (const n of NODES) assert.ok(!ancestorsOf[n.id][n.id], `${n.id} is its own ancestor`);
});

test('every box links to a guide page that exists', () => {
  for (const n of NODES.filter((n) => n.file)) {
    const md = new URL(`../../src/content/docs/guides/${n.file}.md`, import.meta.url);
    assert.ok(existsSync(md) || existsSync(new URL(`${md.href}x`)), `no guide for ${n.file}`);
  }
});

test('collect finds everything reachable, once', () => {
  const map = { a: ['b', 'c'], b: ['d'], c: ['d'], d: [] };
  assert.deepEqual(Object.keys(collect('a', map)).sort(), ['b', 'c', 'd']);
});
