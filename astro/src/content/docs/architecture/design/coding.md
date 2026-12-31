---
title: "Coding conventions"
description: "How code is written in every repository, and the rules for each language."
---

<div class="points">

**Summary**

- Code and comments are in English. Screen text is based on English, with Japanese translations kept in a dictionary.
- Generated files are not edited by hand. Fix the source `protocol.json` and generate them again.
- Fine details of formatting are left to each language's checks ([Static analysis](/architecture/design/static-analysis/)).
- Site videos are silent MP4, with real-robot videos at 640×360. Images are PNG, with photos 800 px wide and at most 100 KB.

</div>

The "Basis" column gives standards or official guides that set the same rule, or examples from several projects. If there is only one source it says "Reference", and if none applies it says "Own".

## In every repository

@tbl-h17 lists the rules kept in every repository.

| Item | Rule | Basis |
|---|---|---|
| Code and comments | Written in English | Own |
| Screen text | Wrap English sentences used as keys in `tr('…')`, and write the Japanese in the translation dictionary (smabo-app's `i18n.dart`, smabo-web's `i18n/ja.ts`). Sentences not in the dictionary appear in English | Example: using the English sentence itself as the key and showing English when there is no translation is the same as [GNU gettext](https://www.gnu.org/software/gettext/manual/gettext.html) and [Qt](https://doc.qt.io/qt-6/i18n-source-translation.html) |
| README | Keep two: `README.md` in English and `README.ja.md` in Japanese | Example: putting English in `README.md` and other languages in files with a language code, such as `README.ja.md`, is common ([Lara Translate's guide](https://blog.laratranslate.com/how-to-localize-a-readme-file-github)) |
| Topic names and types | Written only in smabo-protocol's `protocol.json` (type contents in `messages.json`). Each repository's `protocol_gen.*` is made by `gen.py`, so do not edit it by hand (its top says "GENERATED … Do not edit") | Example: making each language's code from one definition is the same as ROS 2's [rosidl](https://docs.ros.org/en/jazzy/Concepts/Advanced/About-Internal-Interfaces.html) and [Protocol Buffers](https://protobuf.dev/overview/) |
| Secrets | Signing keys (`*.keystore`, `key.properties`) and Wi-Fi settings are not committed (`.gitignore`) | Guide: do not put secrets in source code ([OWASP Secrets Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html)) |
| Units | Follow ROS's rules. Angles in radians, lengths in m, speeds in m/s and rad/s (screens may show degrees) | Standard: [REP-103](https://www.ros.org/reps/rep-0103.html) |
| Commands and results | Commands with a result carry an `id`, and the result comes back with the same `id` ([Topics and messages](/architecture/design/topics/)) | Standard: the same shape as the id in [JSON-RPC 2.0](https://www.jsonrpc.org/specification) |

: Rules kept in every repository {#tbl-h17}

@fig-g18 shows the flow from topic names and types to each repository's code.

![From protocol.json and messages.json, gen.py makes the copies for smabo-ros, smabo-sim, smabo-mcu, smabo-web and smabo-app. If a copy is out of date, that repository's CI fails](/images/design/protocol-gen.drawio.svg)

: Flow from the definition to each repository's code {#fig-g18}

## Branches and commits

@tbl-k31 lists branches and commits.

| Item | Rule | Basis |
|---|---|---|
| Branches | Branch from main. Names start with the kind (`feat/`, `fix/`, `docs/`, `refactor/`, `release/`) | Example: branching from main is the same as [GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow) and [GitLab flow](https://archives.docs.gitlab.com/16.0/ee/topics/gitlab_flow.html). Putting the kind in the branch name is our own |
| Commit messages | One line in Japanese saying what was done (for example 「サーバーの名前を別スレッドで探し、ほかのタスクを止めない」, "look up the server's name in another thread so other tasks are not held up") | Own |
| Bringing changes into main | Merge through a pull request after CI passes | Example: the same as [GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow) and GitLab's "Pipelines must succeed" ([description](https://docs.gitlab.com/user/project/merge_requests/auto_merge/)) |
| Versions | `x.y.z`. To bump the version, change the number on a `release/x.y.z` branch, then tag and release | Example: the number format is the same as [Semantic Versioning 2.0.0](https://semver.org/spec/v2.0.0.html). [npm](https://docs.npmjs.com/about-semantic-versioning), [Cargo](https://doc.rust-lang.org/cargo/reference/semver.html) and [pub](https://dart.dev/tools/pub/versioning) use this format too |

: Branches and commits {#tbl-k31}

@fig-b24 shows the flow from branching to merging and releasing.

<pre class="mermaid">
flowchart LR
    main["main"] -- branch --&gt; br["Working branch&lt;br/&gt;feat/, fix/, docs/, refactor/"]
    main -- branch --&gt; rel["release/x.y.z&lt;br/&gt;change the number"]
    br --&gt; pr["pull request"]
    rel --&gt; pr
    pr --&gt; ci{"CI passes?"}
    ci -- No --&gt; fix["Fix and push"]
    fix --&gt; ci
    ci -- Yes --&gt; mg["Merge into main"]
    mg -. for release/ .-&gt; tag["Tag the merge point&lt;br/&gt;(e.g. v0.10.0)"]
</pre>

: From a branch to a release {#fig-b24}

## Site videos and images

These are the rules for new videos (`public/video/`) and images (`public/images/`) put on the site, such as in the guides.
The numbers follow values often recommended in guides for video and images on the web.
How the design document's diagrams are drawn is in [How this document is made](/architecture/design/about-this-doc/).

@tbl-v52 lists the rules for videos.

| Item | Rule | Basis |
|---|---|---|
| Format | MP4 (H.264, `yuv420p`). Put the playback information at the start (`-movflags +faststart`) | Example: the guides of [the University of Warwick](https://warwick.ac.uk/services/idg/services-support/web/sitebuilder2/manual/content/resize-video) and [LSUHSC](https://www.lsuhsc.edu/webredesign/hero_video_guidance.aspx) use MP4, and [web.dev](https://web.dev/articles/replace-gifs-with-videos) makes them with H.264 and `yuv420p` |
| Sound | No audio track (silent) | Example: the University of Warwick's guide recommends making autoplaying videos without an audio track. According to [MDN](https://developer.mozilla.org/en-US/docs/Web/Media/Guides/Autoplay), autoplay cannot be blocked if there is no audio track |
| Resolution | Real-robot videos in the guides are 640×360 (16:9). Up to 1280×720, including screen videos | Own (matching the current guides' real-robot videos). For the upper limit, for example, LSUHSC's guide says 720p and the University of Warwick's says up to 1280×720 |
| Quality | CRF 28 (in the range 20–28). At 640×360, this comes to around 100–250 kbps | Example: the University of Warwick's guide says 20–28 starting from 25, and web.dev uses CRF 25. 28 matches the size of the current guides' real-robot videos |
| File size | Under 10 MB each. Real-robot videos up to about 300 KB each | Example: LSUHSC's and the University of Warwick's guides say under 10 MB. 300 KB matches the current guides' real-robot videos (130–480 KB) |
| Embedding | Loop like a GIF with `<video autoplay loop muted playsinline>` | Example: web.dev replaces GIFs this way. MDN says `playsinline` is needed to autoplay in Safari |
| File names | Words are separated by `-` (for example `smabo-neck-manual.mp4`). English versions end with `-en` | Guide: [Google Search Central](https://developers.google.com/search/docs/crawling-indexing/url-structure) recommends `-` rather than `_` to separate words in URLs |

: Rules for site videos {#tbl-v52}

@tbl-v53 lists the rules for images.

| Item | Rule | Basis |
|---|---|---|
| Width | Photos 800 px wide. Screenshots 1200 px wide | 800 px for photos is our own (keeps PNG photos within the size of the current guides' photos). For screenshots, for example, [TinySEO](https://tinyseo.com/blog/best-image-size-for-website) says about 1200 px for body images, and [HubSpot](https://blog.hubspot.com/website/image-size-for-website) and [ShortPixel](https://shortpixel.com/blog/best-image-size-for-websites/) say 1200 px wide for article images |
| File size | Photos at most 100 KB each, screenshots at most 200 KB | Example: TinySEO, HubSpot and ShortPixel say at most 200 KB. 100 KB for photos matches the current guides' photos (30–110 KB) |
| Format | New and replaced images are PNG. Diagrams that can be drawn are SVG | Own (keeping the site's images PNG). [web.dev](https://web.dev/articles/choose-the-right-image-format) says PNG for detailed pictures and vector for diagrams that can be drawn. For photos, web.dev and TinySEO recommend WebP |
| Compression | Reduce to 256 colors and save without dithering (Pillow's `quantize` and `optimize`) | Own (to keep PNG photos under 100 KB) |
| Moving pictures | Use video, not GIF (@tbl-v52) | Guide: web.dev recommends `<video>` rather than GIF for moving pictures |
| File names | Words are separated by `-` (for example `mcu-config-copy.png`). English screens end with `-en` | Guide: [Google Search Central](https://developers.google.com/search/docs/crawling-indexing/url-structure) recommends `-` rather than `_` to separate words in URLs |

: Rules for site images {#tbl-v53}

## Per language

### Dart (smabo-app, smabo_server)

@tbl-c54 lists the rules for Dart.

| Item | Rule | Basis |
|---|---|---|
| File names | Lowercase with `_` (for example `face_screen.dart`) | Guide: the language's official guide ([Effective Dart: Style](https://dart.dev/effective-dart/style)) |
| Style checks | Follow the `flutter_lints` rules (`analysis_options.yaml`) | Guide: Flutter's official checks ([flutter_lints](https://pub.dev/packages/flutter_lints)) |
| Doc comments | Describe classes and functions with `///` | Guide: the language's official guide ([Effective Dart: Documentation](https://dart.dev/effective-dart/documentation)) |
| Server | `packages/smabo_server` must not depend on Flutter (so it runs in Dart on a PC too) | Own |
| Tests | Put them in `test/` as `*_test.dart` | Guide: the tool's rule (`dart test` runs `*_test.dart` in `test/`; [package:test](https://pub.dev/packages/test)) |

: Rules for Dart {#tbl-c54}

### TypeScript (smabo-web, smabo-ros's screen)

@tbl-e52 lists the rules for TypeScript.

| Item | Rule | Basis |
|---|---|---|
| File names | Screen components start with a capital (for example `Drive.tsx`). Others start lowercase (for example `driveModes.ts`) | Example: starting screen component files with a capital is the same as the React style guides of [Airbnb](https://github.com/airbnb/javascript/tree/master/react) and [Dynatrace](https://developer.dynatrace.com/develop/reference/react-style-guide/) |
| Type checks | Checked with `strict` (`tsconfig.json`) | Guide: the tool's default (`strict` is on in the settings `tsc --init` makes too; [TypeScript: strict](https://www.typescriptlang.org/tsconfig/#strict)) |
| State | Global state lives in a `zustand` store. What the user chose is saved to `localStorage` and restored ([Keeping the state after a reload](/architecture/design/web/#keeping-the-state-after-a-reload)) | Own |
| Tests | Put them next to the source file as `*.test.ts` | Own |

: Rules for TypeScript {#tbl-e52}

### Python (smabo-mcu, smabo-sim, smabo-ros)

@tbl-h7 lists the rules for Python.

| Item | Rule | Basis |
|---|---|---|
| File names | Lowercase with `_` (for example `servo_bank.py`) | Guide: the language's official guide ([PEP 8](https://peps.python.org/pep-0008/#package-and-module-names)) |
| Microcontroller | Write so it can be imported in both MicroPython and Python on a PC (for example, use `asyncio` when there is no `uasyncio`), so the tests run on a PC | Own |
| ROS 2 | Separate the calculation-only parts (for example odometry) from the parts that connect to ROS. The calculation parts can be tested without ROS | Own |
| Tests | Put them in `tests/` (each package's `test/` in smabo-ros) as `test_*.py` | Guide: the tool's rule (pytest finds and runs `test_*.py`; [pytest](https://docs.pytest.org/en/stable/explanation/goodpractices.html)) |

: Rules for Python {#tbl-h7}
