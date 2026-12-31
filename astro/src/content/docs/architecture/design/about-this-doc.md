---
title: "About this document"
description: "How this design document divides its chapters, shapes its pages, is written and draws its figures, and why."
---

<div class="points">

**Summary**

- Chapters are divided by who reads them and what they want to know. Earlier chapters cover the whole; later ones cover the inside of components.
- Every page starts with a "Summary" and uses headings and bullet lists so it can be skimmed.
- Figures with many lines are drawn in draw.io, and flow diagrams in Mermaid.

</div>

This page is an explanation for people who fix the design document.
When adding chapters or pages, follow the rules here.

## Order of chapters

Earlier chapters cover the whole, and later chapters cover the inside of components.

- **Chapters 1–3** (Know): What it is for and what it is made of. Everyone reads these first.
- **Chapters 4–8** (Mechanisms): Promises between components and with users (corresponding to basic design). Changing them means fixing the other side too.
- **Chapters 9–11** (Inside): How things are built that can be changed within one component, and the robot's body (corresponding to detailed design).
- **Chapters 12–15** (Reference): Rules, flow diagram collections, decision records and appendices. Looked up when needed.

The first page of chapters 2–14 is that chapter's overview. It lists what the chapter covers and cards for its pages.

Why this order was chosen is in [How chapters are divided](#how-chapters-are-divided).

@tbl-m77 lists what each chapter contains and who reads it.

| Chapter | Contents | Main readers |
|---|---|---|
| 2. Requirements | Who uses it for what, and what it should do. The devices and versions needed to run it, and standards | Everyone |
| 3. Overall structure | Component roles, where they run, startup order | Everyone |
| 4. Communication | How things connect, routing and control, config relay, list of topics | People making components or external programs |
| 5. Security | What attacks are considered, and how far they are prevented | Everyone |
| 6. Features | Joints, driving and sensors, image processing, speech, LLM | Users, people making components |
| 7. Screens | What each screen contains | Users, people fixing screens |
| 8. External programs | How to write them | People making external programs |
| 9, 10. Inside components | Files and calculations of smabo-app, smabo-web, smabo-sim, smabo-ros and the microcontroller | People fixing that component |
| 11. Hardware | Design files for 3D-printed parts, bill of materials, shapes, dimensions, printing, how to check | People printing parts, people changing shapes |
| 12. Development rules | Testing, coding, checks | People fixing components |
| 13. Sequence diagram collection | Flows for each guide operation and each attack | People who want to follow flows in detail |
| 14. Decisions and issues | Why each approach was chosen, the technology chosen. What it cannot do, what has not been checked yet | Everyone |
| 15. Other | Design principles. How this design document is made, and why. How this site works. Tuning smabo-ros. Appendices | Everyone, people fixing the design document or site |

: What each chapter contains and who reads it {#tbl-m77}

## Finding what you want to read

@tbl-c73 lists the page for each thing you might want to know.

| What you want to know | Page |
|---|---|
| How components connect and talk | [How communication works](/architecture/design/communication/) |
| What data flows | [Topics and messages](/architecture/design/topics/) |
| What happens when two people operate at once | [Control](/architecture/design/routing/#control-only-one-browser-can-drive-at-a-time) |
| Using other motors, devices or sensors | [Shared information for joints, driving and sensors](/architecture/design/robot-info/) |
| Connecting your own program | [Writing external programs](/architecture/design/external-programs/) |
| How it is moved by voice or the LLM | [Speech](/architecture/design/speech/), [LLM and MCP](/architecture/design/llm/) |
| What attacks are prevented | [Security](/architecture/design/security/) |
| Fixing the microcontroller's program | [The microcontroller's structure](/architecture/design/mcu/) |
| Who uses it for what, and what it should do | [Use cases](/architecture/design/usecases/), [Functional requirements](/architecture/design/functional/), [Non-functional requirements](/architecture/design/non-functional/) |
| Devices and versions needed to run it | [Environment requirements](/architecture/design/environment/) |
| Technology chosen, and why | [Technology choices](/architecture/design/tech-choices/) |
| List of screens and what they contain | [Screen specifications](/architecture/design/screens/) |
| Startup order and running processes | [System startup](/architecture/design/startup/) |
| Rules for testing, coding, structure and checks | [Testing policy](/architecture/design/testing/), [Coding conventions](/architecture/design/coding/), [Structure and design patterns](/architecture/design/patterns/), [Static analysis](/architecture/design/static-analysis/) |
| What runs on which device, and which ports it uses | [Deployment](/architecture/design/deployment/) |
| What it cannot do, and remaining issues | [Limits and open issues](/architecture/design/limits/) |
| Setting items and defaults | [The microcontroller's settings](/architecture/design/mcu-config/) |
| What happens behind each guide operation | [Guide flows](/architecture/design/guide-flows/) |

: The page for each thing you might want to know {#tbl-c73}

## How evidence is written

Rules and decisions state the evidence for why they are so.
Evidence is looked for from the top of @tbl-r01 down, and the first kind that applies is written.

| Kind | Contents | Examples |
|---|---|---|
| Standard | International standards, national standards, specifications of standards bodies | ISO, IEC, IEEE, JIS, RFC, W3C, ROS REPs |
| Guidance | Guidance from public bodies or industry groups, official guidance for languages and tools | Approach to Writing Official Documents (Council for Cultural Affairs, Japan), JTF Japanese Style Guide, OWASP, Effective Dart, PEP 8 |
| Example | Cases where several products, sites or guides use the same shape | GitHub flow and GitLab flow, Google's and Microsoft's writing guides |
| Research | Results of research or surveys | Papers |
| Reference | Only one source, with no other product or site found using the same shape. Treated as reference only | TurtleBot3's instructions |
| Original | smabo's own rule, matching none of the above | Paragraphs of at most two sentences |

: Kinds of evidence {#tbl-r01}

Evidence is written as follows.

- A link to the source.
- Examples are written only when two or more products, sites or guides use the same shape.
- Anything with only one source found is marked "Reference", written so that it is clearly only a reference. Anything with no source is "Original".
- When there are also examples of other shapes, say so.
- When only part of a rule is original, say which part.

## How chapters are divided

@tbl-j22 lists how chapters are divided.

| Decided | Why | Evidence |
|---|---|---|
| Divide chapters by reader and what they want to know | International standards hold that design documents are written in separate views matched to each reader's (stakeholder's) concerns ([ISO/IEC/IEEE 42010](https://www.iso.org/standard/74393.html), IEEE 1016). A study also found that whether developers find a document useful depends more on the kind of information they are looking for than on its format ([Ernst & Robillard, 2023](https://arxiv.org/abs/2305.17286)) | Standard |
| Order them: purpose and requirements, the whole, promises, insides, reference | Earlier chapters cover the whole, later ones the inside of components. Readers can stop once they have what they wanted. Chapters 4–8 are promises between components (corresponding to basic design), and chapters 9 and 10 are how things are built that can be changed within one component (corresponding to detailed design). Changing a promise means fixing the other side too, so promises can be read first | Example ([arc42](https://arc42.org/overview) starts with introduction, goals and constraints, then the overall structure, internal structure, cross-cutting concepts, decisions, risks and glossary. [Google's design docs](https://www.industrialempathy.com/posts/design-docs-at-google/) also start with context and goals and go from overview to detail) |
| Gather the overall structure, components and glossary on the first page | So that a first-time reader can grasp the whole on one page | Example (arc42's section 1 "Introduction and goals" and section 3 "Context", and the "Overview" of Google's design docs, all come at the start of the document) |
| Separate requirements from the technology chosen | Requirements are "what must be kept", technology is "what the design chose". Mixing them makes it hard to tell what may change from what may not. Technology chosen goes in the same chapter as the decision records | Example (arc42 separates section 2 "Constraints" and section 4 "Solution strategy" ([section 2](https://docs.arc42.org/section-2/), [section 4](https://docs.arc42.org/section-4/)). Google's design docs also separate goals and non-goals (requirements) from the body of the design) |
| Put security in a chapter separate from features | Security is not one feature; it touches every component and all communication. While nothing else touches everything, the chapter is simply named Security | Example (arc42's section 8 "Cross-cutting concepts" ([description](https://docs.arc42.org/section-8/)), and Google's design docs write "cross-cutting concerns" separately from features) |
| Gather how components are built inside into one chapter | So that the insides of every component can be found in the same chapter. smabo-ros goes here too, not in the external programs chapter | Reference (arc42's section 5 layers the internal structure of each part under the overall structure in the same shape ([description](https://docs.arc42.org/section-5/)); only one source) |
| Do not mix explanations, lists and procedures on one page | Usage procedures go in the guides, explanations of mechanisms in the design document, and lists (topics, screens) on their own pages ([Diátaxis](https://diataxis.fr/)) | Example (Diátaxis; Canonical has adopted it for its product documentation. [Canonical](https://ubuntu.com/blog/diataxis-a-new-foundation-for-canonical-documentation)) |
| One topic per page | Long pages are hard to search even with a table of contents (on the right). When a page has two topics, split it | Original |
| Gather why each approach was chosen on a separate page | Reasons for decisions are overlooked when mixed into explanations of mechanisms. What was decided, other options and reasons are written in one place in the same shape ([Design decisions](/architecture/design/decisions/); the shape is [Nygard's ADR](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions)) | Example (ADRs; AWS's ([description](https://docs.aws.amazon.com/prescriptive-guidance/latest/architectural-decision-records/welcome.html)) and Microsoft Azure's ([description](https://learn.microsoft.com/en-us/azure/well-architected/architect-role/architecture-decision-record)) guidance also recommend the same shape) |
| Put an overview page at the start of each chapter | The top page leads to chapter overviews, and the overviews lead to each page. Adding or renaming pages does not require fixing the top page. Chapters with only one page get one in the same shape, for when pages are added later. 15. Other, a collection of assorted content, does not get one | Example ([Docusaurus](https://docusaurus.io/docs/sidebar/items) can give each chapter (category) an entry page listing its pages as cards. [MediaWiki's documentation patterns](https://www.mediawiki.org/wiki/Documentation/Patterns/Landing_page) recommend landing pages that are broad and shallow, leading to detailed pages step by step) |

: How chapters are divided {#tbl-j22}

## Shape of the site

@tbl-c99 lists the shape of the site.

| Decided | Why | Evidence |
|---|---|---|
| Put a numbered list of chapters and pages on the left | This is "local navigation", moving sideways within the same section. A list is said to suffice for two or three levels, with breadcrumbs used when deeper ([NN/g: Local Navigation](https://www.nngroup.com/articles/local-navigation/), [NN/g: Breadcrumbs](https://www.nngroup.com/articles/breadcrumbs/)). This design document has two levels, chapters and pages, so there are no breadcrumbs | Example (the default shape of [Docusaurus](https://docusaurus.io/docs/sidebar), [Starlight](https://starlight.astro.build/) and the [Read the Docs theme](https://sphinx-rtd-theme.readthedocs.io/en/latest/configuring.html)). Not putting breadcrumbs on shallow sites is also the same as the UK government's [GOV.UK](https://design-system.service.gov.uk/components/breadcrumbs/) and [ONS](https://service-manual.ons.gov.uk/design-system/components/breadcrumbs) design systems |
| Put an in-page table of contents on the right | In-page links help on long pages. A table of contents that stays while scrolling keeps you from getting lost ([NN/g: In-Page Links](https://www.nngroup.com/articles/in-page-links-content-navigation/)). On narrow screens it becomes "On this page" at the top | Example (the default shape of [Docusaurus](https://docusaurus.io/docs/markdown-features/toc) and [Starlight](https://starlight.astro.build/)). Putting a table of contents on long pages is the same as the [GOV.UK](https://design-guide.publishing.service.gov.uk/components/content-list) and [NHS](https://service-manual.nhs.uk/design-system/components/contents-list) design systems |
| Put "Previous" and "Next" at the bottom of pages | So the chapters can be read on in order | Example (the default shape of [Starlight](https://starlight.astro.build/) and the [Read the Docs theme](https://sphinx-rtd-theme.readthedocs.io/en/latest/configuring.html)) |
| Do not make the body too wide | Overly long lines are hard to read, and a study found people prefer short to medium lines ([Dyson, 2004](https://gwern.net/doc/design/typography/2004-dyson.pdf)). The body keeps the site's default width, and only large figures are widened | Standard ([WCAG 2.2 1.4.8](https://www.w3.org/WAI/WCAG22/Understanding/visual-presentation) limits line length to 40 characters for Japanese; whether the current width fits this has not been checked). Research |

: Shape of the site {#tbl-c99}

## Shape of pages

@tbl-g65 lists the shape of pages.

| Decided | Why | Evidence |
|---|---|---|
| Start with 3–5 "Summary" points | Writing the important things first lets readers decide within the first few lines whether to read on. People skim web pages by their headings and first few words ([NN/g: Layer-Cake Pattern](https://www.nngroup.com/articles/layer-cake-pattern-scanning/), [NN/g: Concise, Scannable, and Objective](https://www.nngroup.com/articles/concise-scannable-and-objective-how-to-write-for-the-web/)) | Standard ([ISO 214](https://www.iso.org/standard/4084.html), on writing abstracts of documents). Guidance ("show the conclusion early" in the [Approach to Writing Official Documents](https://www.bunka.go.jp/seisaku/bunkashingikai/kokugo/hokoku/pdf/93731901_01.pdf)). Example (writing the important things first is the same as the [GOV.UK](https://guidance.publishing.service.gov.uk/writing-to-gov-uk-standards/writing-guidelines/clear-structure/) and [ONS](https://service-manual.ons.gov.uk/content/writing-for-users/structuring-content) writing guides) |
| Use words in headings that tell what is inside | Developers search by following headings and names as clues ([Lawrance et al., 2013](https://web.engr.oregonstate.edu/~burnett/Reprints/TSE-IFT-2013-asprinted.pdf)) | Research. Guidance ("make it possible to grasp the whole by following the headings" in the [Approach to Writing Official Documents](https://www.bunka.go.jp/seisaku/bunkashingikai/kokugo/hokoku/pdf/93731901_01.pdf)) |
| Write sections of the same kind in the same order | Decisions go "Decided, Other options, Why, Details", screens go "figure, numbered table, states". With a consistent shape, from the second one on you know where to look | Original |
| Write screens as a numbered figure with a table per number | Figure numbers and table rows match one to one, so each part's function can be found ([Balsamiq: Annotations](https://balsamiq.com/learn/annotations/)). The table columns follow the items of Japanese screen design documents (item, kind, behavior, input/output) (see [How to write screen design documents](https://www.issoh.co.jp/column/details/19788/); only one source) | Example (numbered annotations are the same as [Balsamiq](https://balsamiq.com/learn/annotations/), [GitHub's Annotation Toolkit](https://github.blog/enterprise-software/collaboration/level-up-design-to-code-collaboration-with-githubs-open-source-annotation-toolkit/) and [Whimsical](https://help.whimsical.com/article/666-annotating-files-for-more-detail)). Matching the table columns to Japanese screen design documents is a reference (only one source) |

: Shape of pages {#tbl-g65}

## How it is written

@tbl-c41 lists how it is written. These rules were made for the Japanese text; the English pages follow the same structure.

| Decided | Why | Evidence |
|---|---|---|
| One topic per paragraph, at most two sentences | Long paragraphs get skipped when skimming | Original |
| Bullet lists for three or more items in a row (conditions, cases, reasons), numbered lists for procedures | The sequence can be seen at a glance | Guidance ("use bullet lists when listing three or more pieces of information" in the Approach to Writing Official Documents) |
| Tables when comparing several things from the same viewpoints | Column headings show what is compared | Original |
| Do not make a bullet list of what two sentences can say. No one-item lists, no nesting three or more deep | Making everything a list cuts connections and reasons, making it harder to read | Original |
| Body text in polite form (です・ます), plain form in summaries, tables and figures | To keep short parts short | Body text: guidance (the Approach to Writing Official Documents makes polite form the basis for explanations and public information). Plain form: original |
| Call the same thing by the same word on every page | The words are in the table on the [top page](/architecture/design/) | Original |
| Write only the current design | Previous designs and how things changed are not written. That history is in each repository | Original |

: How it is written {#tbl-c41}

The details of the rules are in `tools/design-writing/README.md` in the site's repository.

### Sentences and symbols

@tbl-r02 lists the rules for sentences and symbols in the Japanese text.

| Decided | Evidence |
|---|---|
| At most 100 characters per sentence. At most three commas (、) per sentence | Guidance ("keep sentences short" in the [Approach to Writing Official Documents](https://www.bunka.go.jp/seisaku/bunkashingikai/kokugo/hokoku/pdf/93731901_01.pdf)). 100 characters and three are a reference (defaults of [textlint's rules for technical writing](https://github.com/textlint-ja/textlint-rule-preset-ja-technical-writing); only one source) |
| No more than six kanji in a row | Reference (textlint's default; only one source) |
| One point per sentence | Guidance ("one point per sentence" in the Approach to Writing Official Documents) |
| Write the conclusion first, then the reasons | Guidance ("show the conclusion early, then explain the reasons and details" in the Approach to Writing Official Documents) |
| No double negatives. No repeated particles | Guidance (Approach to Writing Official Documents) |
| No ra-dropping, weak phrasing ("I think…" and the like) or redundant phrasing | Reference (textlint's rules; only one source) |
| Abbreviations give the original term where they first appear | Guidance ("show the original term before using an abbreviation" in the Approach to Writing Official Documents) |
| Punctuation is 、 and 。 | Guidance ([JTF Japanese Style Guide](https://www.ospn.jp/osc2013-spring/pdf/osc2013spring_jtf_style_guide.pdf), Approach to Writing Official Documents) |
| Digits and Latin letters are half-width. Kanji, kana, symbols and brackets are full-width | Guidance (JTF Japanese Style Guide) |
| No space between half-width and full-width characters | Guidance (JTF Japanese Style Guide) |
| Write the final long vowel of katakana words (ブラウザー, モーター) | Guidance (JTF Japanese Style Guide) |
| Write numbers in Arabic numerals. Write 箇所 as か所 | Guidance (Approach to Writing Official Documents) |
| Do not use ！ or ？ | Guidance (the JTF Japanese Style Guide says business writing should not overuse ？ and use 。 instead). Not using ！ is original |
| Brackets are basically （） and 「」 | Guidance (Approach to Writing Official Documents) |
| Headings sum up what is inside | Guidance ("make it possible to grasp the whole by following the headings" in the Approach to Writing Official Documents) |

: Rules for sentences and symbols {#tbl-r02}

### Bullet lists

@tbl-r03 lists the rules for bullet lists.

| Decided | Evidence |
|---|---|
| Make a bullet list of three or more items in a row | Guidance (Approach to Writing Official Documents) |
| Put an introductory sentence before a bullet list | Guidance (the Approach to Writing Official Documents' example writes "There are the following five." before listing). Example ([Google's](https://developers.google.com/style/lists) and [Microsoft's](https://learn.microsoft.com/en-us/style-guide/scannable-content/lists) writing guides) |
| Keep items in the same form (if one ends in a noun, all do) | Example ([Google's](https://developers.google.com/style/lists) and [Microsoft's](https://learn.microsoft.com/en-us/style-guide/scannable-content/lists) writing guides) |
| No one-item bullet lists | Original |
| Number items only when the order matters | Example ([Google's](https://developers.google.com/style/lists) and [Microsoft's](https://learn.microsoft.com/en-us/style-guide/scannable-content/lists) writing guides) |
| Use the same leading symbol throughout the document | Guidance ("use the symbols at the start of bullet lists consistently within a document" in the Approach to Writing Official Documents) |
| End items with nouns where possible | Original |

: Rules for bullet lists {#tbl-r03}

### Figures and tables

Figures and tables get a number and a title on each page. After a figure, table or card group, one line of space is left (@tbl-r04).

| Decided | Evidence |
|---|---|
| Table titles go above tables, figure titles below figures | Example (IEEE paper style ([Purdue OWL: IEEE](https://owl.purdue.edu/owl/research_and_citation/ieee_style/tables_figures_and_equations.html)), and the guides of [Penn State](https://courses.ems.psu.edu/styleforstudents/node/1946) and [NC State](https://grad.ncsu.edu/students/etd/etd-guide/tables-figures)) |
| Figures and tables get a title, not just a number | Example (Penn State, NC State) |
| Figures and tables are referred to by number in the text before they appear | Example (APA paper style ([Purdue OWL: APA](https://owl.purdue.edu/owl/research_and_citation/apa_style/apa_formatting_and_style_guide/apa_tables_and_figures.html)), NC State's guide) |
| No line break between "Figure"/"Table" and its number | Reference (the LaTeX convention of writing `Figure~\ref{…}`, joining them with a non-breaking space. [LaTeX/Labels and Cross-referencing](https://en.wikibooks.org/wiki/LaTeX/Labels_and_Cross-referencing); only one source) |
| Do not refer by position, as in "the figure below" or "above" | Example (APA paper style ([Monash University: APA 7th](https://guides.lib.monash.edu/apa-7/tables-and-figures)) and [Google's](https://developers.google.com/style/accessibility) and [Microsoft's](https://learn.microsoft.com/en-us/style-guide/accessibility/writing-all-abilities) writing guides recommend not referring with words of position). The Approach to Writing Official Documents recommends using "下記" (below), but this design document refers by number, so it does not use it |
| Leave one line of space between a figure or table and the next paragraph | Example ([NDSU](https://www.ndsu.edu/cfwriters/disquisitions/dqkb/non-text-items)'s guide recommends one blank line between figures or tables and the text or headings. The [University of Utah](https://gradschool.utah.edu/thesis/handbook/spacing-requirements.php)'s guide says it should not be narrower than the line spacing) |
| Leave one line of space after a row of cards too | Original (as with figures and tables, so the end of a group can be seen) |
| The one line of space comes from styling, not from added blank lines | Reference ([UNLV](https://www.unlv.edu/sites/default/files/media/document/2026-04/TD_Font_Spacing_Language_Accessibility_and_Formatting_Guidelines_Spring_2026.pdf)'s guide recommends spacing with paragraph spacing settings, because screen readers read blank lines one by one; only one source) |

: Rules for figures and tables {#tbl-r04}

Numbers are not written by hand.
Written as follows, numbers are added at build time, and references become numbered links.

- On the line right after a table or figure, write its title and label (`: Title {#tbl-name}`, or `{#fig-name}` for figures).
- In the text, refer to it with `@tbl-name` or `@fig-name`.

The build stops if any of the following applies.

- There is no title.
- Nothing refers to it.
- The first reference comes after the figure or table.

On English pages, numbers appear as "Figure" and "Table".

### Checks

The sentence rules are checked with textlint.
Running `npm run lint:design` in `astro` in the site's repository checks every page of the Japanese design document.
"Referring by position" and "an introductory sentence before bullet lists", which textlint cannot check, are checked by the rules in `astro/textlint-rules/`.

## How figures are drawn

@tbl-k2 lists how figures are drawn.

| Decided | Why | Evidence |
|---|---|---|
| Structure, connection, state and screen figures in draw.io (`.drawio.svg`) | Mermaid places lines automatically, so in figures with many lines they cross and become hard to read. draw.io lets you decide where things go. The file contains the editing data, so the same file can be fixed | Original |
| Sequence diagrams, class diagrams and flowcharts in Mermaid | Flow diagrams have a fixed way of placing lines, so they are readable when drawn automatically and can be fixed as text | Original |
| Draw smabo's appearance from the real CAD data | So the picture does not differ from the real thing | Original |
| One message per figure | The figure's title becomes the message itself | Original |

: How figures are drawn {#tbl-k2}

The details of how to draw them are in `tools/design-figures/README.md` in the site's repository.
