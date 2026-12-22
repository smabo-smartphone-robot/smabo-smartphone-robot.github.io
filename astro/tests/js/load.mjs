// Runs a script from public/js in a sandbox with an empty page, and returns
// what it hands to window.__smaboTest (no browser, no packages to install).
import { readFileSync } from 'node:fs';
import vm from 'node:vm';

export function load(name) {
  const document = {
    readyState: 'complete',
    querySelectorAll: () => [],
    addEventListener: () => {},
  };
  const window = { __smaboTest: {}, location: { pathname: '/' } };
  window.document = document;
  const code = readFileSync(new URL(`../../public/js/${name}.js`, import.meta.url), 'utf8');
  vm.runInNewContext(code, { window, document, location: window.location });
  return window.__smaboTest;
}
