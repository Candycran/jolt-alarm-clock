# Jolt asset pack

Missing runtime assets only. The Stitch HTML files, design system and original opaque mascot are deliberately excluded.

## Setup (Windows / VS Code)

Extract the ZIP, open the `Jolt-assets` folder in VS Code and run in its terminal:

```powershell
python -m pip install Pillow
python fetch_assets.py
```

Internet access is needed for this one-time step. The script downloads eight static TTFs (Regular, Medium, SemiBold and Bold for each family), their original SIL OFL licences, and Google's Material Symbols Outlined font temporarily to render the 11 required icons into the six colour variants. The Material Symbols font is not kept. The Apache 2.0 licence is saved alongside the icons. No system font installation is performed. The application will load the bundled fonts in a later implementation step. If only fonts are wanted, use `python fetch_assets.py --fonts-only`. After setup, move the `assets` directory into the Jolt repository root. Keep the licence files.

Network downloads were not executable in the preparation environment; the downloader was syntax-checked but its online operation must be verified locally. Until it runs, the interface PNGs are original outline approximations, not exact Material Symbols. The included SVGs remain fallback source artwork even after the PNGs are replaced.

## Assets ready in this archive

- `assets/images/jolt_mascot.png`: 606 × 606 transparent PNG, derived from the supplied original, preserving clock-hand eyes and gloss; background and cast shadow removed, outer padding cropped.
- `assets/icons/jolt.ico`: Windows icon with 16, 24, 32, 48, 64, 128 and 256 pixel frames.
- `assets/icons/jolt_app.png`: 256 × 256 icon for other uses.
- `assets/icons/interface/{white,muted,dark,yellow,orange,danger}/`: eleven transparent 96 × 96 PNGs per colour. Display at approximately 20–24 logical pixels. Names match the exported Stitch prototypes, including edit/delete icons in dynamically generated HTML.
- `assets/icons/source/`: eleven original white outline SVG fallback designs.
- `assets/sounds/`: four original synthesized six-second, mono, 44.1 kHz, 16-bit PCM WAV alarm loops. No external music or samples were used. Loop with the audio player; preview briefly and at a comfortable volume.

Sound mapping: `classic_bell.wav` (traditional bell-like tone), `digital_chime.wav` (ascending digital pattern), `sharp_pulse.wav` (firm intermittent pulses), `soft_marimba.wav` (gentle pitched percussion approximation). These are synthesized approximations rather than recordings of instruments.

## Attribution and sources

The mascot was supplied by the user; confirm your rights to redistribute it before publishing publicly. The fallback icons and alarm tones were created for Jolt; no third-party artwork or samples were used in them.

- Chakra Petch: https://github.com/google/fonts/tree/main/ofl/chakrapetch (SIL OFL 1.1)
- JetBrains Mono: https://github.com/JetBrains/JetBrainsMono/tree/v2.304 (SIL OFL 1.1)
- Material Symbols: https://github.com/google/material-design-icons (Apache 2.0)

No CDN or external network access is required to use the finished application after assets have been retrieved and bundled.
