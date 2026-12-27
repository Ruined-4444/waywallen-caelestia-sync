# Changelog

All notable changes to this project are documented here.

## 0.2.0

### Added
- Recognition of the `owe-scene` renderer.
- Support for `owe-web`.
- Detection of `scene.pkg` project paths.
- Preview GIF discovery.
- Improved renderer diagnostics.
- Dry-run testing support.

### Fixed
- Renderer detection incompatibility.
- Preview discovery for newer renderers.

### Verified
- Detection of the active `owe-scene` process.
- Discovery of `preview.gif`.
- Successful Caelestia palette application.
- Real synchronization on Arch Linux.

## 0.1.0

### Added
- Initial Python synchronization service.
- Original Waywallen renderer detection.
- Project path detection through `--path`.
- Preview image discovery.
- Dynamic Caelestia palette application.
- systemd user service.
- Arch Linux PKGBUILD.

### Limitations
- Narrower renderer compatibility.
- No native image or video renderer support.
