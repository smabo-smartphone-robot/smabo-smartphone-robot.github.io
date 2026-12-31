# smabo-smartphone-robot.github.io

*English / [日本語](./README.ja.md)*

The official site of the smabo project (GitHub Pages).

Site: <https://smabo-smartphone-robot.github.io/>

<p align="center">
  <a href="https://smabo-smartphone-robot.github.io/"><img src="docs/images/site.webp" alt="The top page of the smabo site" width="720"></a>
</p>

The site is made with [Astro Starlight](https://starlight.astro.build). The text, settings and images are all in [astro/](astro/) (how to write and the commands are in [astro/README.md](astro/README.md)).

```
.
├── astro/                     # the site itself (Astro Starlight)
│   ├── src/content/docs/      # the text (English guides, top page and design document; Japanese under ja/)
│   ├── public/                # images, videos, wiring diagrams, assembly videos, site scripts
│   ├── drafts/                # drafts that are not published
│   └── templates/             # template for the assembly video pages
├── slide/                     # presentation slides (not part of the site)
└── .github/workflows/         # automatic publishing to GitHub Pages
```

## Publishing (deploy)

Pushing to the `main` branch makes GitHub Actions ([deploy.yml](.github/workflows/deploy.yml)) build `astro/` and publish it to GitHub Pages.
Under Settings → Pages → Build and deployment, Source must be set to "GitHub Actions".
