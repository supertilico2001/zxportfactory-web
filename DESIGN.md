# ZX Port Factory — editorial design

## Direction
An original bilingual retro-computing magazine with the energy of the 1980s and 1990s print era. Workbench pixel-inspired headlines, warm paper-toned article cards, contrasting dark editorial chrome, an original ZX masthead and a restrained spectrum of print-like accents. Do not copy the typography, layout, logos or artwork of an existing magazine.

## Visual system
- Dark ink backgrounds: `#181715`, `#22201d`, `#2b2924`. Cream text `#f7f0e2` and muted `#c8bfb0`.
- Paper article surfaces: `#f0e9d8`, dark text `#27211b`, secondary text `#62594c`.
- Spectrum-inspired accents: warm yellow `#f6db62` (primary interaction), red `#ee6555`, green `#a6d88c`, cyan `#7cdbdb`.
- Editorial titles, navigation, controls and metadata in Workbench by Jens Kutílek / the Workbench Project Authors (SIL OFL 1.1), a free Amiga-inspired recreation. Proportional IBM Plex Sans remains the reading face, with appropriate fallbacks. Locally hosted Latin WOFF2 fonts with SIL Open Font License texts under `docs/assets/fonts/`; no remote font calls.
- Authentic atmosphere from generated editorial photographs (CRT retro workshop and music workstation). External news photographs are credited and visually labelled as archive photographs, not screenshots.
- Intentional hard offset ink shadows on cards, masthead emblem and prominent buttons echo print registration. They are advisory design findings, not a usability failure; keep restrained.
- Content width 1320px, responsive breakpoints at 1100, 800 and 520px. Independently scrollable navigation with persistent search on small screens.

## Quality targets
- Readable body text and labels, visibly focused controls, sufficient contrast and comfortable touch actions.
- Clear hierarchy and paired ES/EN pages. No misleading social links or fictitious news.
- Preserve source credits, routes, search, filters, language controls and RSS.
- Keep Caviar Series clearly distinguished from independent editorial coverage.
- Review desktop/tablet/mobile, keyboard operation and reduced motion. Do not automatically rewrite or publish based on detector output; review advice in context.
