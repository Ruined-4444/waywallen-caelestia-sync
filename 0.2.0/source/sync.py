"""
Ruined-Alejandro
26/12/2026
"""
"""Synchronize Wallpaper Engine wallpapers rendered by Waywallen with Caelestia.

External per-user service: it reads renderer process arguments and uses the
preview image shipped beside the selected Wallpaper Engine project. It does
not patch Waywallen or Caelestia files and does not require root privileges.
"""
from __future__ import annotations

import argparse
import logging
import os
import sys
import time
from pathlib import Path

LOG = logging.getLogger("waywallen-caelestia-sync")
PREVIEW_NAMES = (
    "preview.gif",
    "preview.png",
    "preview.jpg",
    "preview.jpeg",
    "preview.webp",
)
IMAGE_SUFFIXES = {".gif", ".png", ".jpg", ".jpeg", ".webp", ".avif"}
# Older package builds used the first two names. Current Open Wallpaper Engine
# builds can expose the shorter owe-* executable names (for example /usr/bin/owe-scene).
RENDERER_NAMES = {
    "waywallen-wescene-renderer",
    "waywallen-weweb-renderer",
    "owe-scene",
    "owe-web",
    "owe-cli-scene",
    "owe-cli-web",
}


def read_cmdline(proc_dir: Path) -> list[str] | None:
    try:
        raw = (proc_dir / "cmdline").read_bytes()
        if not raw:
            return None
        return [part.decode("utf-8", errors="replace") for part in raw.split(b"\0") if part]
    except (OSError, PermissionError):
        return None


def renderer_project_path(argv: list[str]) -> Path | None:
    """Return the project path passed to a supported Waywallen renderer.

    Handles both --path VALUE and --path=VALUE. For OWE scene binaries, also
    supports the standalone-style positional scene.pkg argument.
    """
    if not argv or Path(argv[0]).name not in RENDERER_NAMES:
        return None

    raw_path: str | None = None
    for index, item in enumerate(argv):
        if item == "--path" and index + 1 < len(argv):
            raw_path = argv[index + 1]
            break
        if item.startswith("--path="):
            raw_path = item.partition("=")[2]
            break

    if not raw_path and Path(argv[0]).name in {"owe-scene", "owe-cli-scene"}:
        # Standalone OWE usage can pass scene.pkg as a positional argument.
        for item in reversed(argv[1:]):
            if item.lower().endswith(".pkg"):
                raw_path = item
                break

    if not raw_path:
        return None

    candidate = Path(raw_path).expanduser()
    try:
        return candidate.resolve(strict=True)
    except (OSError, RuntimeError):
        return None


def preview_for_project(project_path: Path) -> Path | None:
    """Resolve a project's preview image, or use the path itself if it is an image."""
    if project_path.is_file() and project_path.suffix.lower() in IMAGE_SUFFIXES:
        return project_path

    # For scene.pkg, preview assets are normally siblings in the workshop folder.
    folder = project_path if project_path.is_dir() else project_path.parent
    if not folder.is_dir():
        return None

    try:
        files = {item.name.lower(): item for item in folder.iterdir() if item.is_file()}
    except OSError:
        return None

    for name in PREVIEW_NAMES:
        candidate = files.get(name)
        if candidate and candidate.stat().st_size > 0:
            try:
                return candidate.resolve(strict=True)
            except (OSError, RuntimeError):
                continue
    return None


def discover_previews(proc_root: Path = Path("/proc")) -> list[tuple[int, Path]]:
    """Find preview images from active Waywallen Wallpaper Engine renderers."""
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

        LOG.debug("Renderizador reconocido (PID %s): %s", entry.name, Path(argv[0]).name)
        LOG.debug("Proyecto activo: %s", project)
        preview = preview_for_project(project)
        if preview is None:
            LOG.warning(
                "Se reconoció el renderizador PID %s, pero no hay preview compatible junto a %s. "
                "Se buscaron: %s",
                entry.name,
                project,
                ", ".join(PREVIEW_NAMES),
            )
            continue
        LOG.debug("Preview encontrado: %s", preview)
        found.append((int(entry.name), preview))

    # For multiple active renderers, newest PID approximates the latest started.
    found.sort(key=lambda item: item[0], reverse=True)
    return found


def file_fingerprint(path: Path) -> tuple[str, int, int]:
    stat = path.stat()
    return (str(path.resolve()), stat.st_mtime_ns, stat.st_size)


def apply_preview(preview: Path) -> None:
    """Use Caelestia's own helpers to apply the dynamic palette."""
    try:
        from caelestia.utils.scheme import Scheme
        from caelestia.utils.theme import apply_colours
        from caelestia.utils.wallpaper import get_colours_for_wall
    except ImportError as exc:
        raise RuntimeError(
            "No se pudieron importar los módulos de Caelestia. Comprueba que "
            "Caelestia esté instalado para /usr/bin/python."
        ) from exc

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
                    "si hay un renderizador reconocido, revisa el aviso sobre su preview."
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
            except Exception as exc:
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
me encantas garl
"""