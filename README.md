# Rumman (رُمّان) — Drag. Drop. Done.

Fast **GTK 4 + Cairo** radial drag-and-drop file converter and compressor.

## Packages

This repository produces **two** `.noarch.rpm` packages from `rumman.spec`:

1. **`rumman`** — Standalone desktop application, desktop integration, and KDE/Sway/Hyprland Wayland `gtk4-layer-shell` edge strip (no GNOME dependency).
2. **`rumman-gnome-helper`** — Companion GNOME Shell extension (`rumman-helper@rumman.app`) depending on `gnome-shell` for GNOME Wayland drag detection.

## Installation on Fedora

### Fedora Kinoite (KDE) / Sway / X11
Install only the core package (no `gnome-shell` pulled in):

```bash
sudo dnf install https://github.com/saifdiv432/rumman/releases/latest/download/rumman-latest.noarch.rpm
```

### Fedora Silverblue (GNOME) / Sadeem OS
Install both `rumman` and `rumman-gnome-helper`:

```bash
sudo dnf install \
  https://github.com/saifdiv432/rumman/releases/latest/download/rumman-latest.noarch.rpm \
  https://github.com/saifdiv432/rumman/releases/latest/download/rumman-gnome-helper-latest.noarch.rpm
```

## License

GNU General Public License v3.0 or later — see [LICENSE](LICENSE).
