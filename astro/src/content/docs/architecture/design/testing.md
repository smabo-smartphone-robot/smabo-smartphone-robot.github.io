---
title: "Testing policy"
description: "What is checked, at which stage, with which tools, and the criteria for calling it done."
---

<div class="points">

**Summary**

- Testing has three stages: unit tests per component, end-to-end runs in the simulator, and checks on the real robot.
- Unit tests run without hardware. CI runs in every repository.
- CI must pass completely before merging. What can only be checked on the real robot is recorded for each release.

</div>

A testing policy gives the scope, stages, environment and pass criteria of testing (see [IEEE 829](https://wikipedia.com/wiki/IEEE_829); succeeded by ISO/IEC/IEEE 29119-3).

## Test stages

@fig-h94 shows the flow of the test stages.

<pre class="mermaid">
flowchart LR
    unit["Unit tests&lt;br/&gt;(per component, CI)"] --&gt; sim["End-to-end tests&lt;br/&gt;(server + smabo-sim)"] --&gt; real["Checks on the real robot&lt;br/&gt;(phone, microcontroller)"]
</pre>

: Flow of the test stages {#fig-h94}

@tbl-n45 lists what each stage checks.

| Stage | What it checks | Environment | Who, when |
|---|---|---|---|
| Unit tests | Calculations, conversions and rules inside a component (for example control, odometry, merging settings, matching ids) | Each repository's CI and a local PC. No hardware | Every pull request (CI) |
| End-to-end tests | The flow when components are connected (connecting, commands arriving, results coming back) | The server on a PC (`dart run smabo_server`) and smabo-sim. smabo-ros and a headless browser if needed | When a feature is added |
| Checks on the real robot | What only real devices show (motors, servos, sensors, voice, radio) | The phone, microcontroller and assembled robot | Before a release |

: What each stage checks {#tbl-n45}

## Unit tests

@tbl-c0 lists the unit tests.

| Repository | Tool | Count | Mainly checks |
|---|---|---|---|
| smabo-app | `flutter test` | 61 | Commands and results, drawing the face, settings, routing speech, image processing, translations |
| smabo_server (inside smabo-app) | `dart test` | 161 | Relay and routing, control, odometry, joints and mobile robots, obstacles, LLM and MCP, checking where connections come from |
| smabo-web | Vitest | 94 | Handling messages from the server, conversions, merging settings, translations |
| smabo-mcu | pytest (Python on a PC) | 144 | Settings, boards, base kinematics, motors and dead man, drivers, encoders, Wi-Fi setup over Bluetooth, LiDAR, sensors, servos, connection |
| smabo-sim | pytest | 133 | Imitating the microcontroller and phone (including matching the real microcontroller), REST API, worlds, MuJoCo |
| smabo-ros | colcon test (pytest) | 124 | Bridge routing, time conversion, odometry, robot configuration |
| smabo-ros's screen | Vitest | 33 | ROS type conversion, TF, robot models |
| smabo-extension-template | pytest | 5 | Connecting and reconnecting, warning about a different number, the three examples |
| The site | `node --test` | 11 | The roadmap diagram's links and guide pages, how the system map's lines are split and how text wraps |

: Unit tests {#tbl-c0}

The counts are the number of tests as of 2026-12-22.

- **Running without hardware**: smabo-mcu imitates MicroPython's `machine` and others in `tests/conftest.py` and runs in Python on a PC.
- **Expected values in files**: Where components need the same answer, as with odometry, pairs of inputs and answers are written in JSON. smabo-protocol's `odometry_cases.json` is shared by the server's and smabo-ros's tests.

## CI

In every repository except the site, GitHub Actions runs on every push to main and every pull request. The site's runs when changes reach main, and publishes it (@tbl-d42).

| Repository | What CI does |
|---|---|
| smabo-app | `flutter analyze`, `flutter test`, `dart analyze` and `dart test` (server) |
| smabo-web | ESLint, type check and build (`npm run build`), `npm test` |
| smabo-mcu | ruff, pytest, compiling every file |
| smabo-sim | ruff, mypy, pytest. Also checks out smabo-mcu and checks that the driving copies behave the same as the real code |
| smabo-ros | Build and `colcon test` on ROS 2 Jazzy, checks of Python (ruff, mypy), XML and shell, the screen's ESLint, tests and build |
| smabo-extension-template | pytest |
| smabo-protocol | ruff, checking the generated files ([Static analysis](/architecture/design/static-analysis/)) |
| The site | JS tests, checking the design document's text, build and link check, publishing |

: CI {#tbl-d42}

What the checks contain is in [Static analysis](/architecture/design/static-analysis/).

## Pass criteria

@tbl-c51 lists the pass criteria.

| Item | Criterion |
|---|---|
| Merging | CI passes completely |
| Releasing | The version number and tag match (smabo-web's release CI checks this). Record what was checked on the real robot and what was not |
| Not checked on the real robot | Written in [Limits and open issues](/architecture/design/limits/#not-checked-on-the-real-robot-yet) |

: Pass criteria {#tbl-c51}

## Not tested

@tbl-h54 lists what is not tested.

| Target | Reason |
|---|---|
| What cloud LLMs answer | The answers change every time. Only whether the tool-call round trip works is checked, with a fake LLM and a local LLM |
| The microcontroller's real pins, I2C and PWM | Cannot run on a PC. Checked on the real robot |
| Fine timing of network delays and disconnections | Varies with the environment. Measurements are in [Tuning smabo-ros](/architecture/design/smabo-ros-tuning/) |

: Not tested {#tbl-h54}
