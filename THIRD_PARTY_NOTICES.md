# Third-party notices

Jolt incorporates third-party software and assets. Their respective upstream licences apply independently of any licence chosen for Jolt's original source code.

| Component | Upstream source |
| --- | --- |
| Python | https://www.python.org/ |
| Tcl/Tk | https://www.tcl-lang.org/ |
| CustomTkinter | https://github.com/TomSchimansky/CustomTkinter |
| Pillow | https://github.com/python-pillow/Pillow |
| Pygame and its bundled native dependencies | https://github.com/pygame/pygame |
| darkdetect | https://github.com/albertosottile/darkdetect |
| packaging | https://github.com/pypa/packaging |
| PyInstaller | https://github.com/pyinstaller/pyinstaller |
| Chakra Petch (SIL Open Font License 1.1) | https://github.com/google/fonts/tree/main/ofl/chakrapetch |
| JetBrains Mono (SIL Open Font License 1.1) | https://github.com/JetBrains/JetBrainsMono |
| Google Material Symbols (Apache License 2.0) | https://github.com/google/material-design-icons |

Font licence texts are included in their respective folders under `assets/fonts/`. The Material Symbols licence is in `assets/icons/MATERIAL_SYMBOLS_LICENSE.txt`. See [ASSETS.md](ASSETS.md) for the mascot, animation and original synthesized tones. User-imported audio is not part of Jolt's distribution.

The build script copies available installed package licence and notice files into `third-party-licenses/` and writes the installed versions into `BUILD-INFO.txt`. This is a starting inventory, not a certification of compliance. Before public binary distribution, check that the complete upstream terms, notices and any required corresponding source or relinking arrangements are supplied for the actual bundled versions, especially Pygame (LGPL 2.1) and its native dependencies. Keep the required Python and Tcl/Tk notices, the PyInstaller bootloader terms and all asset notices. Verify permission to redistribute the original mascot and its Canva-derived animation. The build script does not choose a licence for Jolt's original source code.

For the release procedure, see [docs/RELEASING.md](docs/RELEASING.md). The bundled native libraries can include SDL2, SDL2_image, SDL2_mixer, SDL2_ttf, FreeType, libjpeg, libogg, libopus, libpng and zlib. Review the actual distribution for all native dependencies and their applicable notices; this list is not exhaustive.
