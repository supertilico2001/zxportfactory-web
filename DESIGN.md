# ZX Port Factory design

## Direction
A dark, contemporary editorial magazine with retro-computing character; energetic accents, restrained ornament, and dense but comfortable information hierarchy. News and platform discovery should take priority over decorations. Caviar Series content is clearly distinguished from independent editorial coverage.

## Existing visual system
- Page background: `#111316`; surface: `#191d21`; panel: `#20252b`; borders: `#333940`.
- Primary text: `#f2f1e9`; secondary text: `#a9afb4`.
- Primary interactive accent: `#d9fa42`; supplementary orange: `#ff814a`; blue: `#77b7ef`.
- Current typeface: Arial, Helvetica, sans-serif. Evaluate improvements for readability without requiring unnecessary remote font loads.
- Sharp editorial cards, crisp borders, generous image areas and restrained retro stripes. Do not remove intentional brand elements merely to silence a generic detector.
- Maximum content width: 1320px. Responsive breakpoints at 950px and 600px.

## Quality targets
- Body and functional text should be comfortably legible; review undersized metadata, navigation and labels.
- Give actionable controls clear visual hierarchy, comfortable hit areas and visible focus.
- Keep heading hierarchy, logical page reading order, sensible spacing and meaningful alternative text.
- The ES and EN layouts must handle different text lengths without clipping.
- Preserve existing navigation, language switches and source links. Test desktop and mobile before visual releases.
- Avoid redundant kickers, arbitrary gradients, glow and decorative badges unless they serve the editorial or brand purpose.

## Boundaries
Impeccable findings are evidence for review, not mandatory design prescriptions. Establish a baseline; prioritize accessibility and functional issues. Do not automatically rewrite or publish visual changes. Generated HTML is rebuilt from the source templates and stylesheet, not edited page by page.
