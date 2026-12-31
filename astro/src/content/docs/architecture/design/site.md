---
title: "How this site works"
description: "How this site, which hosts the guides and the design document, is built. It also covers how the roadmap and the 3D assembly videos work, and how the top page's intro videos and the portrait videos are made."
---

<div class="points">

**Summary**

- The site is made with Astro's Starlight, built by GitHub Actions and hosted on GitHub Pages.
- English is the default (`/`), and Japanese lives under `/ja/`. The design document is also kept in both languages.
- The top page's intro video is a carousel split by scene. Phones get portrait videos, and screens 768px or wider get landscape videos.
- The intro videos are made by rendering smabo's 3D model in Blender. Portrait videos are rendered again with a portrait camera.
- Icons in the roadmap, the left list and the system diagram are line drawings, not emoji. Parts in the 3D assembly videos are made from STEP files.

</div>

This page is an explanation for people who fix the site.
The site's repository is `smabo-smartphone-robot.github.io`, and the site itself is in `astro`.

## Overall structure

@tbl-s10 lists what the site is made of.

| Role | What is used | Where |
|---|---|---|
| Page generation | Astro (static site generator) and Starlight (documentation site theme) | `astro/astro.config.mjs` |
| Language | English is the default (`/`), Japanese is `/ja/`. Pages without an English version show the Japanese content. The language switch is a link to the same page in the other language | `astro/src/content/docs/` and `ja/` |
| Publishing | When something lands on `main`, GitHub Actions builds it and puts it on GitHub Pages | `.github/workflows/deploy.yml` |
| Checks | For each pull request, it runs the JavaScript tests, the design document text checks (textlint) and the build | `.github/workflows/check.yml` |
| Broken links | The build stops if links between pages or links to headings are broken (starlight-links-validator) | `astro.config.mjs` |
| Analytics | External scripts run in a thread separate from the page (Partytown) | `astro.config.mjs` |

: What the site is made of {#tbl-s10}

These Starlight components are replaced.
All are in `astro/src/components/`.

- **Header**: Keeps the logo and site name, the language switch and the GitHub link in the header, even on phones.
- **PageTitle**: Shows a guide's one-line description under the page title.
- **Sidebar, PageSidebar, Pagination, MarkdownContent**: The design document's own left list, right table of contents, next-page card and chapter overview cards.

## Kinds of pages

@tbl-s20 lists how each kind of page is built.

| Kind | Where | How it is built |
|---|---|---|
| Top page | `/`, `/ja/` | Starlight's `splash` (no left list). Shows the intro video, feature videos and the roadmap |
| Guides | `/guides/…` | The left list is split into the same three stages as the roadmap (`sidebar` in `astro.config.mjs`) |
| Getting Started | `/guides/getting-started/` | Where the top page's "Start building smabo" leads. Summarizes the three stages and what each stage needs |
| Design document | `/architecture/design/…` | Not listed with the guides; opened by URL. The left list is assembled each time a page opens (`astro/src/designSidebar.ts`) |
| Assembly videos | `/assembly_movie/…` | A single HTML file containing three.js and the parts' 3D models (glTF). Shows the order and direction parts fit together in 3D |

: Kinds of pages {#tbl-s20}

Figure and table numbers in the design document are added at build time (`astro/src/plugins/remark-figrefs.mjs`).
How to write them is in [About this document](/architecture/design/about-this-doc/).

## Interactive diagrams

Interactive diagrams in pages are drawn by scripts in `astro/public/js/`.
None uses external libraries (except the design document's Mermaid diagrams), and when JavaScript does not run, they can still be read as ordinary links or text.

@tbl-s30 lists what each script does.

| Script | What it draws | Pages that use it |
|---|---|---|
| `roadmap.js` | The guide roadmap. Pressing a box shows a description and lets you move to the guide | Top page, Getting Started, each guide |
| `sysmap.js` | A diagram of what flows between components | Each guide, roadmap descriptions |
| `hero-slides.js` | The top page's intro video carousel | Top page |
| `site.js` | Startup procedure pop-ups, and the top page's content appearing on scroll | All pages |
| `design-ui.js` | Shows only the first few rows of long design document tables, opened with a button | Design document |

: Scripts for interactive diagrams {#tbl-s30}

`roadmap.js` and `sysmap.js` have tests in `astro/tests/js/`.

### Roadmap

The roadmap's boxes and lines are written in one place, `NODES` and `EDGES` in `roadmap.js`.
The roadmaps on the top page, Getting Started and each guide are all drawn from this data.

@tbl-s31 lists what was decided for the roadmap.

| Decided | How |
|---|---|
| Show which guides to read first | Hovering over a box changes the color of the boxes and lines to read before it (`is-prereq`) and those that can be read after it (`is-unlock`). The boxes before and after are found in advance by following the lines |
| Show the current guide | A guide page writes its own box in `data-active`, and that box glows. With two or more, they glow in turn every 0.9 seconds |
| Line crossings | The line passing over is drawn with a bridge-like arc, and the line passing under gets a white gap |
| Stage divisions | The background is colored in three bands (Basics, Transform, Extensions) by the devices needed |
| Description bubbles | Shown when a box is pressed. Placed to the right of the box, or to the left if it does not fit, or in the middle of the screen if that does not fit either. It can be moved by its handle, and pressing outside closes it |
| Boxes that are not glowing | Text and icons are #5b6372 on light screens and #c3c7cf on dark screens (`smabo.css`) |

: What was decided for the roadmap {#tbl-s31}

### Icons

The roadmap boxes, the guides' left list and the system diagram boxes carry the same line icons.
They used to be emoji, but emoji look different on each OS and their color cannot be changed with CSS, so they were replaced with line icons.

The icons are line icons from Tabler Icons (v3.62.0, MIT license).
Only two, the robot arm and smabo-ros, were drawn for smabo with the same line width.
Tabler had nothing suitable for the robot arm, and smabo-ros is shaped as a PC joined to smabo.

@tbl-s32 lists how the icons are drawn.

| Where | How it is drawn |
|---|---|
| Roadmap | `ICONS` in `roadmap.js` holds only the lines (`path`) of the icons used. Line color and width (1.8) are set by `.node__icon`, and white on glowing boxes |
| Guides' left list | Items get the class `sb-ico--<name>` (`astro.config.mjs`). `smabo.css` makes the icon a CSS mask and fills it with the text color |
| System diagram | `ICONS` in `sysmap.js` holds only the lines of the four boxes' icons. They are placed before the name, and the icon and name together are centered in the box. Line color is set by `.sys-icon` |

: How the icons are drawn {#tbl-s32}

### System diagram

`sysmap.js` draws what flows between smabo-web, smabo-app, smabo-mcu and smabo-ros.
Each page writes what flows on that page in `data-flows`.
Only those flows are drawn in color; other lines are faded and unnamed.

Lines are drawn by these rules.

- **Line colors**: By how things connect. WebSocket is blue, WebRTC yellow, REST green.
- **smabo-mcu settings**: Settings (REST) from smabo-web to smabo-mcu are drawn as two lines through smabo-app, because smabo-app's server relays them.
- **smabo-ros**: The extensions frame is drawn joined below the frame of smabo itself.

### Other behavior

`site.js` does the following.

- **Startup procedure pop-ups**: When a link to the startup procedure has heading ids in `data-steps`, only those steps are shown in a pop-up without leaving the page. When JavaScript does not run, it opens as an ordinary link.
- **Enlarging diagrams**: Design document diagrams can be enlarged with a button (`<dialog>`).
- **Mermaid**: Only on pages whose source has `pre.mermaid`, Mermaid is loaded from a CDN to draw the diagrams.

## 3D assembly videos

The guides' assembly steps and ranges of motion are shown in HTML files in `astro/public/assembly_movie/`, embedded in the guides with `<iframe>`.
You can rotate by dragging and zoom by pinching to see them from any direction.

@tbl-s35 lists what was decided for the 3D assembly videos.

| Decided | How |
|---|---|
| Works as one file | three.js and the parts' 3D models (glTF GLB) are put inside the HTML. The model is Base64-encoded into `<script id="glbData">`, and read from `models/` only when that is empty |
| How steps are shown | Parts move from their exploded positions to their assembled positions. The slider and the back/forward buttons below advance the steps, and the list on the left picks a step. Pressing a part moves to its step |
| Part shapes | Made from STEP files by splitting each face into triangles (OCP). Faces do not share points at their borders, so edges are crisp and flat faces shine flat |
| Search | The video pages alone do not appear in search; when embedded in a guide, they are read as part of the guide (`noindex, indexifembedded`) |
| Range-of-motion videos | Small files without models, loading three.js (0.160.0) from unpkg |

: What was decided for the 3D assembly videos {#tbl-s35}

Parts used to be made from STL files.
STL has many long, thin triangles, which made the shading uneven and crumpled-looking, so they were remade from STEP files.
Part positions were found by overlaying the old model, and the part names were kept the same, so the HTML's behavior is unchanged.

## Guide images

Of the guide images, these two kinds are rendered from smabo-hardware's 3D models.

- **Images of parts to print**: Rendered from STEP files in their printing orientation, placed on a 220mm build plate. The orientations are in `tools/print-images/orientations.json`.
- **Pictures of smabo**: Rendered in Blender from STEP and STL files. How to make them is in `tools/robot-figures/README.md`.

## Design document pages

Design document pages are built by replacing Starlight components.
@tbl-s37 lists how design document pages are built.

| Part | How it is built | Where |
|---|---|---|
| Section tabs | Shows the design document's four sections as tabs under the header | `DesignTabs.astro` |
| Page head | Shows the chapter number, section and reading time (1 minute per 600 characters) | `PageTitle.astro` |
| Table of contents | Shown in a box at the top of the page. When that box leaves the screen, it is shown in the right column | `PageToc.astro`, `PageSidebar.astro` |
| Hiding the left list | Hidden with "Hide" and brought back with the button before the title. The choice is kept on the next page (`localStorage`). It is read before the list is drawn, so a hidden list does not flash | `DesignNavToggle.astro` |
| Next page | Shows the next page as a card with a picture | `Pagination.astro` |
| Chapter overview | At the end of a chapter overview page, lists the chapter's pages as cards. Descriptions come from each page's `description` | `ChapterPages.astro` |
| Long tables | Shows only the first few rows; the rest opens with a button | `design-ui.js` |
| Robot pictures | A button under the picture shows the GLB of the same name in 3D (model-viewer). It loads after the button is pressed | `RobotView.astro` |

: How design document pages are built {#tbl-s37}

## The top page's intro video

The intro video is not one long video but eight short videos split by scene.
Swiping sideways, or pressing the dots under the video, changes the scene.
Going further from the last scene returns to the first.

### How it works

`hero-slides.js` works in this order.

1. Line up the eight videos sideways, and make CSS scroll snap stop at one video at a time.
2. Only the video more than half visible plays from the start. Other videos are paused on their first frame.
3. When a video ends, move to the next scene. After the last comes the first.
4. Load the remaining videos only after the first video can play.

The video row cannot scroll past its ends, so a swipe beyond the last scene is read from finger movement (touch) and horizontal trackpad movement.
It returns to the first only if the swipe started on the last scene.

The dots under the video are the pagination.
They overlap the bottom edge of the video, and are white with a light shadow so they are visible over any picture.

### Switching videos between phones and wide screens

When the screen is narrower than 768px, portrait (9:16) videos play; at 768px or wider, landscape (16:9) videos.
Showing a different picture to fit the screen's shape is called art direction.

`<source media>` in `<video>` can also choose a video, but it does not choose again when the screen's orientation changes.
So a script watches width changes with `matchMedia` and switches the video.

@tbl-s40 lists how it is shown on phone screens.

| Decided | How | Evidence |
|---|---|---|
| Width at which videos are chosen | Portrait videos (`data-dir-sp`) below 768px, landscape videos (`data-dir`) at 768px or wider | Guidance ([web.dev: Art direction](https://web.dev/articles/codelab-art-direction)). That `<source media>` does not choose again on screen changes is written by [HTMHell](https://htmhell.dev/adventcalendar/2024/19/) and [Filament Group](https://github.com/filamentgroup/html-video-responsive) |
| No side margins | Extends past the body frame to the full screen width (`width: 100vw` and `margin-inline: calc(50% - 50vw)`) | Example (a technique called full bleed; [Piccalilli](https://piccalil.li/blog/creating-a-full-bleed-css-utility), [Frontend Masters](https://frontendmasters.com/blog/full-bleed-layout-with-modern-css/)) |
| Video height | From under the header to the bottom of the screen (`100svh` minus the header height) | Reference (only one source; [LOVOT's site](https://lovot.life/) sets its intro video height to `100svh`) |
| Differences in screen shape | The height is between 1.53 and 2 times the width. The video fills the frame (`object-fit: cover`), cutting up to 6% on each side and up to 7% at top and bottom | Original. To keep captions and labels within the uncut area |

: How the intro video is shown on phone screens {#tbl-s40}

`svh` is the screen height while the browser's address bar and bottom tabs are showing.
With `vh`, the video becomes longer by those bars and its bottom edge is hidden behind them.

### Captions on phone screens

Captions in portrait videos are placed by these five rules so that they are not cut off on phones and do not overlap the dots.

- **Width**: Make the text smaller until it fits within 78% of the video width.
- **Height**: Place above the bottom 15% of the video. The pagination dots overlap the bottom edge.
- **Top edge**: Put no labels or small windows in the top 7% of the video.
- **Position per scene**: On the floor just below the robot. In "Using the phone's sensors", where a ball moves below, place it lower down.
- **Two- and four-screen scenes**: At the border between screens ("Transform" and "Extensions").

## Other parts of the top page

Under the intro video, the top page shows four feature videos and the roadmap.
@tbl-s45 lists how they are built.

| Decided | How |
|---|---|
| How videos play | `<video autoplay loop muted playsinline>`. Muted and with `playsinline`, they play in place without going full screen, even on iPhone ([WebKit](https://webkit.org/blog/6784/new-video-policies-for-ios/)). Guide videos are the same |
| Video frames | Every video is put in a 16:9 frame (`object-fit: cover`). `ros-nav-plan-16x9.mp4` is `ros-nav-plan.mp4`'s two side-by-side screens, each cropped to 16:9 |
| Text over videos | A gradient from black to transparent is laid under the video's bottom, with white text on top. Text size follows the video width (`cqi`), so a line does not wrap even on phones |
| Appearing on scroll | When 15% of a group of videos is visible, it floats up from below (`IntersectionObserver`). It runs only once. With the reduced-motion setting (`prefers-reduced-motion`), it does not move |
| The "Assembly without tools" video | The STEP file of the assembled base is split into parts and rendered in Blender. The front cover, the four parts holding the phone, and the back cover slide in from the side in that order. Each overshoots a little and settles back as it fits |

: Other parts of the top page {#tbl-s45}

## How the intro videos are made

The intro videos are rendered in Blender using smabo's 3D model.
How to make them is in `tools/robot-figures/README.md` in the site's repository.

@tbl-s50 lists the kinds of videos.

| Video | Size | Where |
|---|---|---|
| Intro video (whole) | 1280×720 | `astro/public/video/intro/smabo-full.mp4`; the per-scene videos are in the same place |
| Top page scenes (landscape) | 1280×720 | `astro/public/video/intro/top/` (English in `top/en/`) |
| Top page scenes (portrait) | 720×1280 | `astro/public/video/intro/top/sp/` (English in `top/sp/en/`) |
| Portrait version of the intro video (whole) | 720×1280 | `astro/public/video/intro/portrait/` (English in `portrait/en/`). Not on any page now |

: Kinds of intro videos {#tbl-s50}

### Landscape videos

For each scene, the Blender file has two parts.

- **3D scene**: Animates smabo's 3D model and renders it frame by frame to images (EEVEE).
- **Video editing**: Lines up the rendered images, overlays captions and speech bubbles, and makes the video (Blender's video editing features).

### Portrait videos

Portrait videos are not cropped from the landscape videos; the same 3D scenes are rendered again with a portrait camera.
Without cropping, the quality does not drop and the robot does not leave the frame.

Remaking a landscape video as a portrait one is called reframing.
Video editing software features (Adobe Premiere Pro's Auto Reframe) crop the shot footage and follow the subject ([Adobe](https://helpx.adobe.com/premiere/mobile/manage-clips/auto-reframe-video-for-different-aspect-ratios.html)).
smabo's videos start out as 3D, so the same thing is done on the camera side.

Portrait videos are made in this order.

1. From the positions of the robot's parts, measure the robot's center and size for each frame. Smooth over 12 frames before and after so it does not move suddenly.
2. Make the camera portrait, and keyframe the lens shift (Blender's `Shift X`, `Shift Y`) and zoom for each frame. The robot sits in the middle of the frame at about 80% of its width.
3. Re-place captions, speech bubbles and the small camera-video windows for the portrait screen. Titles at the top, captions at the bottom.
4. Scenes that line up several shots, such as "Transform" and "Extensions", are made by joining the rendered images (Python's Pillow and ffmpeg).

## Remaining work

These five things remain.

- The scripts that make the portrait videos are not in the repository yet.
- The portrait version of the whole intro video is not on any page.
- Of the feature videos, those originally 640×360 are slightly blurry on wide screens.
- The script that remakes the 3D assembly video parts from STEP, and the script that makes the "Assembly without tools" video, are not in the repository yet.
- The `PurposePaths`, `SmaboMap` and `FlowPlayer` components are not used on any page.
