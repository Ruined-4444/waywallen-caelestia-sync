"""
Ruined, Alejandro
26/12/2026
"""
# python3
"""
Sincroniza los fondos de pantalla de Wallpaper Engine renderizados por Waywallen con Caelestia.
Esto es intencionalmente un servicio externo para usuarios. 
No modifica archivos de Waywallen ni de Caelestia y no requiere privilegios de administrador al ejecutarse.
"""
from __future__ import annotations

import argparse
import logging
import os
import sys
import time
from pathlib import Path
from typing import Iterable

LOG = logging.getLogger("waywallen-caelestia-sync")
PREVIEW_NAMES = (
    "preview.gif",
    "preview.png",
    "preview.jpg",
    "preview.jpeg",
    "preview.webp",
)
IMAGE_SUFFIXES = {".gif", ".png", ".jpg", ".jpeg", ".webp", ".avif"}
RENDERER_MARKERS = ("waywallen-wescene-renderer", "waywallen-weweb-renderer")


def read_cmdline(proc_dir: Path) -> list[str] | None:
    try:
        raw = (proc_dir / "cmdline").read_bytes()
        if not raw:
            return None
        return [part.decode("utf-8", errors="replace") for part in raw.split(b"\0") if part]
    except (OSError, PermissionError):
        return None


def renderer_project_path(argv: list[str]) -> Path | None:
    """Return the value following --path for a supported Waywallen renderer."""
    if not argv:
        return None
    executable = Path(argv[0]).name
    if not any(marker in executable for marker in RENDERER_MARKERS):
        return None

    for index, item in enumerate(argv[:-1]):
        if item == "--path":
            raw_path = argv[index + 1]
            if not raw_path:
                return None
            candidate = Path(raw_path).expanduser()
            try:
                return candidate.resolve(strict=True)
            except (OSError, RuntimeError):
                return None
    return None


def preview_for_project(project_path: Path) -> Path | None:
    """Resolve a project's preview image, or use the path itself if it is an image."""
    if project_path.is_file() and project_path.suffix.lower() in IMAGE_SUFFIXES:
        return project_path

    folder = project_path if project_path.is_dir() else project_path.parent
    if not folder.is_dir():
        return None

    # Prefer animated previews when present; Caelestia can read GIF previews.
    for name in PREVIEW_NAMES:
        candidate = folder / name
        if candidate.is_file() and candidate.stat().st_size > 0:
            return candidate.resolve()

    # Case-insensitive fallback for projects whose preview uses different casing.
    try:
        by_lower = {item.name.lower(): item for item in folder.iterdir() if item.is_file()}
    except OSError:
        return None
    for name in PREVIEW_NAMES:
        candidate = by_lower.get(name)
        if candidate and candidate.stat().st_size > 0:
            return candidate.resolve()
    return None


def discover_previews(proc_root: Path = Path("/proc")) -> list[tuple[int, Path]]:
    """Find preview images from running Waywallen Wallpaper Engine renderers."""
    found: list[tuple[int, Path]] = []
    try:
        entries = list(proc_root.iterdir())
    except OSError as exc:
        LOG.warning("No se puede leer %s: %s", proc_root, exc)
        return found

    for entry in entries:
        if not entry.name.isdigit():
            continue
        argv = read_cmdline(entry)
        if not argv:
            continue
        project = renderer_project_path(argv)
        if project is None:
            continue
        preview = preview_for_project(project)
        if preview is not None:
            found.append((int(entry.name), preview))

    # If multiple renderers are alive, use the newest renderer process as the
    # best approximation of the wallpaper most recently selected by the user.
    found.sort(key=lambda item: item[0], reverse=True)
    return found


def file_fingerprint(path: Path) -> tuple[str, int, int]:
    stat = path.stat()
    return (str(path.resolve()), stat.st_mtime_ns, stat.st_size)


def apply_preview(preview: Path) -> None:
    """Use Caelestia's own wallpaper/scheme helpers to apply the dynamic palette."""
    try:
        from caelestia.utils.scheme import Scheme
        from caelestia.utils.theme import apply_colours
        from caelestia.utils.wallpaper import get_colours_for_wall
    except ImportError as exc:
        raise RuntimeError(
            "No se pudieron importar los módulos de Caelestia. Comprueba que "
            "Caelestia esté instalado para /usr/bin/python."
        ) from exc

    # Pass pathlib.Path: Caelestia's helper expects a Path-like object.
    data = get_colours_for_wall(preview, no_smart=False)
    scheme = Scheme(data)
    scheme.save()
    apply_colours(scheme.colours, scheme.mode)
    primary = scheme.colours.get("primary", "desconocido")
    secondary = scheme.colours.get("secondary", "desconocido")
    LOG.info("Paleta aplicada desde: %s", preview)
    LOG.info("Colores principales: #%s / #%s", primary, secondary)


def run(interval: float, once: bool = False, dry_run: bool = False) -> int:
    last_fingerprint: tuple[str, int, int] | None = None
    last_missing_state = False
    LOG.info("Sincronizador iniciado; buscando renderizadores de Waywallen...")

    while True:
        candidates = discover_previews()
        if not candidates:
            if not last_missing_state:
                LOG.info(
                    "No se detectó un preview activo. Se seguirá comprobando; "
                    "esto es normal si Waywallen aún no ha iniciado un wallpaper compatible."
                )
            last_missing_state = True
            if once:
                return 1
        else:
            last_missing_state = False
            pid, preview = candidates[0]
            try:
                fingerprint = file_fingerprint(preview)
                if fingerprint != last_fingerprint:
                    if dry_run:
                        LOG.info("DRY-RUN: renderer PID %s usaría %s", pid, preview)
                    else:
                        LOG.info("Wallpaper detectado (renderer PID %s).", pid)
                        apply_preview(preview)
                    last_fingerprint = fingerprint
            except Exception as exc:  # Keep the user service alive on a bad preview.
                LOG.exception("No se pudo aplicar la paleta desde %s: %s", preview, exc)
                if once:
                    return 1

        if once:
            return 0 if candidates else 1
        time.sleep(interval)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Sincroniza los colores de Caelestia con los previews de Waywallen."
    )
    parser.add_argument(
        "--interval", type=float,
        default=float(os.environ.get("WWCS_INTERVAL", "3")),
        help="intervalo de comprobación en segundos (predeterminado: 3)",
    )
    parser.add_argument("--once", action="store_true", help="detectar y aplicar una vez")
    parser.add_argument("--dry-run", action="store_true", help="detectar sin cambiar colores")
    parser.add_argument("--debug", action="store_true", help="activar registros detallados")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if args.interval < 0.5:
        print("El intervalo mínimo es 0.5 segundos.", file=sys.stderr)
        return 2
    logging.basicConfig(
        level=logging.DEBUG if args.debug else logging.INFO,
        format="[%(levelname)s] %(message)s",
    )
    try:
        return run(args.interval, once=args.once, dry_run=args.dry_run)
    except KeyboardInterrupt:
        LOG.info("Sincronizador detenido.")
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
"""
mi amor por ella es mas grande que mi cordura al parecer < GALR 3
"""