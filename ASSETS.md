# Jolt assets

The `assets/` directory contains the resources required by the Windows application. All runtime assets are loaded from local files. The application does not use external fonts, images or audio services while running.

## Inventory

| Resource | Location | Specification |
| --- | --- | --- |
| Full mascot | `assets/images/jolt_mascot.png` | Transparent 1024 × 1024 PNG |
| Header mascot | `assets/images/jolt_header.png` | Transparent 256 × 256 PNG, optimised for small display sizes |
| Ringing animation | `assets/images/jolt_ringing.gif` | 320 × 320, 75 frames, looping |
| Windows icon | `assets/icons/jolt.ico` | 16, 20, 24, 32, 40, 48, 64, 128 and 256 px |
| Application icon | `assets/icons/jolt_app.png` | 256 × 256 PNG |
| Interface icons | `assets/icons/interface/` | 11 symbols in six colour variants |
| Fallback icon artwork | `assets/icons/source/` | Original outline SVGs |
| Fonts | `assets/fonts/` | Chakra Petch and JetBrains Mono; four weights each |
| Alarm sounds | `assets/sounds/` | Four original six-second mono PCM WAV loops, 44.1 kHz, 16-bit |

The header and Windows icons are simplified variants of the full mascot, designed to preserve legibility at small sizes. The animated mascot is based on the supplied Canva clip, with both clock-hand eyes moving. The loop may have a slight discontinuity at its boundary.

## Built-in sounds

- `classic_bell.wav`: bell-like alarm.
- `digital_chime.wav`: ascending electronic tones.
- `sharp_pulse.wav`: intermittent alert pulses.
- `soft_marimba.wav`: gentle pitched percussion.

These tones were synthesised for Jolt, without external recordings or music samples.

## Restoring fonts and interface icons

The checked-in runtime assets are sufficient for normal use. If upstream font or interface icon files need to be restored, activate the project environment and run:

```powershell
python fetch_assets.py
python build_release.py --check
```

Use `python fetch_assets.py --fonts-only` to restore fonts without replacing the interface PNGs. This maintenance operation requires internet access and Pillow; it does not install fonts system-wide or regenerate the mascot, application icons or sounds. Some upstream URLs follow moving branches, so review any resulting changes before committing them.

## Attribution

- [Chakra Petch](https://github.com/google/fonts/tree/main/ofl/chakrapetch): SIL Open Font License 1.1; licence in `assets/fonts/chakra_petch/OFL.txt`.
- [JetBrains Mono](https://github.com/JetBrains/JetBrainsMono/tree/v2.304): SIL Open Font License 1.1; licence in `assets/fonts/jetbrains_mono/OFL.txt`.
- [Material Symbols](https://github.com/google/material-design-icons): Apache 2.0; licence in `assets/icons/MATERIAL_SYMBOLS_LICENSE.txt`. The SVG fallback artwork is separate from the Google symbols.
- Mascot, header and application artwork: project-specific assets derived from the supplied Jolt mascot.
- Ringing animation: derived from the supplied Canva-generated video.

Confirm the applicable redistribution rights for the mascot and animation before public distribution. See [third-party notices](THIRD_PARTY_NOTICES.md) for software attribution and distribution requirements.

Imported user audio is stored outside the repository and is not distributed with Jolt.
