---
title: "Static analysis"
description: "What is checked without running the programs, and the tools and where they run."
---

<div class="points">

**Summary**

- Dart is checked with `flutter analyze`, TypeScript with `tsc` (strict) and ESLint. All run in CI.
- Python is checked with ruff. smabo-sim and smabo-ros also check types with mypy.
- Whether the copies of topics and types match the source is checked for every repository at once by smabo-protocol's CI.

</div>

Static analysis finds mistakes in how code is written and mismatched types without running the program.
What is checked by running it in tests is in [Testing policy](/architecture/design/testing/).

## Checks in use

@tbl-m89 lists the checks in use.

| Repository | Tool | What it checks | Settings | Where it runs |
|---|---|---|---|---|
| smabo-app | `flutter analyze` (Dart's analyzer) | Type errors, unused code, `flutter_lints` style rules | `analysis_options.yaml` (loads `package:flutter_lints/flutter.yaml`) | CI, locally |
| smabo_server (inside smabo-app) | `dart analyze --fatal-infos` | Type errors, unused code (Dart's default rules; infos count as errors too) | ― | CI, locally |
| smabo-web | `tsc` (inside `npm run build`) | Type errors (`strict`), switch fallthrough (`noFallthroughCasesInSwitch`) | `tsconfig.json` | CI, locally |
| smabo-web | ESLint (`npm run lint`) | Recommended JavaScript and TypeScript rules, how React hooks are used | `eslint.config.js` | CI, locally |
| smabo-ros's screen | `tsc` (inside `npm run build`) | Type errors | `web/tsconfig.json` | CI |
| smabo-ros's screen | ESLint (`npm run lint`) | Same as smabo-web | `web/eslint.config.js` | CI |
| smabo-mcu | `python -m compileall` | Whether every file is syntactically valid | ― | CI |
| smabo-mcu, smabo-sim, smabo-ros, smabo-protocol | ruff | Syntax errors, unused names, common bugs (`B`) | `ruff.toml` | CI, locally |
| smabo-sim | mypy | Type errors | `[tool.mypy]` in `pyproject.toml` | CI, locally |
| smabo-ros | mypy | Type errors (rclpy and message types are treated as unknown) | `mypy.ini` | CI, locally |
| smabo-ros | `python -m compileall` | Whether the Python and launch files are syntactically valid | ― | CI |
| smabo-ros | Loading the XML | Whether `package.xml` and the URDF are valid XML | ― | CI |
| smabo-ros | `bash -n` | Whether the shell scripts are syntactically valid | ― | CI |
| smabo-protocol | `gen.py --check` | Whether each repository's generated files (`protocol_gen.*` and so on) match `protocol.json` and `messages.json` | `protocol.json`, `messages.json` | CI (checks out the other repositories side by side) |
| The site | starlight-links-validator | Whether the link targets in the design document and guides exist | `astro.config.mjs` | Every build |

: Checks in use {#tbl-m89}

## What the settings contain

### smabo-app (`analysis_options.yaml`)

- The `flutter_lints` rules are used as they are, with nothing added or removed.
- `packages/**` is excluded from the check. The server (`packages/smabo_server`) is checked by running `dart analyze` and `dart test` inside it.

### smabo-web (`tsconfig.json`)

@tbl-e67 lists smabo-web's type-check settings (`tsconfig.json`).

| Item | Value | Meaning |
|---|---|---|
| `strict` | `true` | Use every strict type check, such as for null handling |
| `noFallthroughCasesInSwitch` | `true` | A switch case falling through is an error |
| `noUnusedLocals`, `noUnusedParameters` | `false` | Unused variables and parameters are not errors |
| `isolatedModules` | `true` | Only code that can be converted file by file (for Vite) |

: smabo-web's type-check settings (`tsconfig.json`) {#tbl-e67}

### Python (`ruff.toml`, mypy)

- ruff uses the default rules (`E4`, `E7`, `E9`, `F`) plus the common-bug rules (`B`).
- smabo-mcu drops `B904` (exception chaining) and `B905` (`strict` in `zip`), because MicroPython lacks those features.
- smabo-mcu's `fastpath.py` does not treat viper types (`ptr8` and so on) as unknown names.
- mypy treats the types of libraries that are not installed (mujoco, aiortc, rclpy and so on) as unknown (`Any`) (`ignore_missing_imports`).
- smabo-ros's `smabo_interfaces` are messages made by the build, so mypy does not read inside them.

### TypeScript (`eslint.config.js`)

- The recommended JavaScript and TypeScript rules (`@eslint/js`, `typescript-eslint`) are used.
- For React hooks, only the two long-standing rules (`rules-of-hooks`, `exhaustive-deps`) are used. The plugin's newer rules are for the React Compiler, which smabo does not use.

## Checks not in use

@tbl-f73 lists the checks not in use.

| Kind | Status |
|---|---|
| Code formatting (enforcing Prettier, `dart format` and so on) | Not checked in CI |
| Type checking smabo-mcu (mypy) | Not added, because there is no type information for MicroPython |
| ROS 2's standard linters (`ament_flake8` and so on) | Not added. Tests are pytest only |
| Dependency vulnerability scanning | Not run in CI |

: Checks not in use {#tbl-f73}
