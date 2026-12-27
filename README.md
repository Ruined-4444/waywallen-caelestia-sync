# Waywallen–Caelestia Dynamic Sync

Automatic dynamic color synchronization between Waywallen Wallpaper Manager and Caelestia Shell on Arch Linux.

**Author:** Ruined-Alejandro  
**Language:** Python  
**Platform:** Arch Linux  
**License:** MIT

## Overview

Waywallen–Caelestia Dynamic Sync is an independent Python service that synchronizes Caelestia's dynamic color scheme with Wallpaper Engine projects running through Waywallen.

The service detects compatible wallpaper renderers, locates their preview images and applies the extracted color palette using Caelestia's Python functions.

It operates as a systemd user service without modifying the internal configuration files of Waywallen, Hyprland or Caelestia.

This project is an external integration, not a native Waywallen plugin.

## Releases

### Version 0.1.0 — Initial release

The first implementation of the synchronization service.

- Detection of the original Waywallen renderer names.
- Project path detection through `--path`.
- Preview image discovery.
- Automatic Caelestia palette application.
- systemd user service.
- Arch Linux package.

Documentation: [Version 0.1.0](0.1.0/README.md)

### Version 0.2.0 — Renderer compatibility improvements

An evolution of version 0.1.0.

- Recognition of the `owe-scene` renderer.
- Recognition of the `owe-web` renderer.
- Support for `scene.pkg` project paths.
- Preview GIF detection.
- Improved renderer diagnostics.
- Successful palette synchronization on Arch Linux.

Documentation: [Version 0.2.0](0.2.0/README.md)

## Installation

The latest documented release is 0.2.0.

### Requirements

- Arch Linux.
- Python.
- Waywallen.
- Caelestia with its Python modules.
- systemd user session.

### Build and install

Clone the repository:

```bash
git clone https://github.com/Ruined-4444/waywallen-caelestia-sync.git
cd waywallen-caelestia-sync
```

Enter the source directory:

```bash
cd 0.2.0/source
```

Check that `PKGBUILD` exists:

```bash
ls -la PKGBUILD
```

Build and install:

```bash
makepkg -si
```

### Enable the synchronization service

```bash
systemctl --user daemon-reload
systemctl --user enable --now waywallen-caelestia-sync-v2.service
```

Enable Caelestia's dynamic scheme:

```bash
caelestia scheme set -n dynamic
```

### Verify the service

```bash
systemctl --user status waywallen-caelestia-sync-v2.service --no-pager -l
```

View logs:

```bash
journalctl --user -u waywallen-caelestia-sync-v2.service -f
```

## Repository structure

- `0.1.0/`: First release, source code, documentation and distribution archive.
- `0.2.0/`: Second release, source code, documentation and distribution archive.
- `CHANGELOG.md`: Project version history.
- `LICENSE`: MIT License.

## Limitations

Compatibility depends on the renderer exposing a recognizable process command line and an accessible preview image.

Native image and video renderers are not claimed as supported by these releases.

The synchronization service does not modify Papirus icon colors.

## License

This project is distributed under the MIT License. See [LICENSE](LICENSE).
