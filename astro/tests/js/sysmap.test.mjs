import { test } from 'node:test';
import assert from 'node:assert/strict';
import { load } from './load.mjs';

const { expandFlows, textWidth, wrap } = load('sysmap').sysmap;
// arrays made in the sandbox have its own Array; compare their contents
const plain = (x) => JSON.parse(JSON.stringify(x));

test('a short label stays on one line', () => {
  assert.deepEqual(plain(wrap('制御値', 200)), ['制御値']);
});

test('lines break after の, not inside a word', () => {
  assert.deepEqual(plain(wrap('手動の速度指令', textWidth('手動の速度'))), ['手動の', '速度指令']);
});

test('a latin word is kept whole and split from the Japanese', () => {
  assert.deepEqual(plain(wrap('smabo-mcu設定変更', textWidth('smabo-mcu設定'))), ['smabo-mcu', '設定変更']);
});

test('a zero-width space is a break hint and is not drawn', () => {
  assert.deepEqual(plain(wrap('速度\u200b指令', 1000)), ['速度指令']);
});

test('the same leg twice is drawn once, with both labels', () => {
  const legs = expandFlows([
    { from: 'app', to: 'web', transport: 'ws', lines: ['センサ値'] },
    { from: 'app', to: 'web', transport: 'ws', lines: ['画像', 'センサ値'] },
  ]);
  assert.deepEqual(plain(legs), [{ from: 'app', to: 'web', transport: 'ws', lines: ['センサ値', '画像'] }]);
});

test('settings for the robot are drawn through the server (two legs)', () => {
  const legs = expandFlows([{ from: 'web', to: 'mcu', transport: 'rest', lines: ['設定'] }]);
  assert.deepEqual(plain(legs.map((l) => `${l.from}>${l.to}`)), ['web>app', 'app>mcu']);
});
