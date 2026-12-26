Name:           rumman
Version:        %{?pkg_version}%{!?pkg_version:1.1.1}
Release:        1
Summary:        Rumman (رُمّان) — Drag. Drop. Done. File Converter & Compressor
License:        GPL-3.0-or-later
URL:            https://github.com/saifdiv432/rumman
Source0:        %{name}-%{version}.tar.gz
BuildArch:      noarch

Requires:       python3
Requires:       python3-gobject
Requires:       gtk4
Requires:       gdk-pixbuf2
Requires:       python3-cairo
Requires:       gtk4-layer-shell
Requires:       hicolor-icon-theme
Recommends:     (ffmpeg or ffmpeg-free)
Recommends:     p7zip
Recommends:     poppler-utils
Recommends:     ImageMagick
Recommends:     ghostscript
Recommends:     qpdf
Recommends:     pngquant
Recommends:     pandoc

%description
Rumman (رُمّان) is a drag-and-drop file converter and compressor built with
GTK 4 and Cairo. Hold Shift while dragging a file (or open files directly with
rumman) to access an instant format wheel for images, video, audio, PDFs, and
archives. Works out of the box on X11 and KDE/Sway/Hyprland Wayland (via
gtk4-layer-shell), and optionally pairs with rumman-gnome-helper on GNOME.

%package gnome-helper
Summary:        GNOME Shell Wayland helper extension for Rumman
Requires:       %{name} = %{version}-%{release}
Requires:       gnome-shell

%description gnome-helper
GNOME Shell extension (rumman-helper@rumman.app) enabling Shift-drag pointer
detection and wheel window placement under GNOME Wayland sessions. Install this
subpackage on Fedora Silverblue / GNOME; omit it on Fedora Kinoite / KDE.

%prep
%setup -q

%build
# Pure Python core + GNOME Shell ESM extension; no native compilation required.

%install
install -D -m 0755 usr/bin/rumman %{buildroot}%{_bindir}/rumman
install -D -m 0644 usr/share/applications/io.github.Rumman.desktop %{buildroot}%{_datadir}/applications/io.github.Rumman.desktop
install -D -m 0644 usr/share/metainfo/io.github.Rumman.metainfo.xml %{buildroot}%{_datadir}/metainfo/io.github.Rumman.metainfo.xml
install -D -m 0644 usr/share/icons/hicolor/scalable/apps/io.github.Rumman.svg %{buildroot}%{_datadir}/icons/hicolor/scalable/apps/io.github.Rumman.svg
install -D -m 0644 usr/share/icons/hicolor/scalable/apps/rumman.svg %{buildroot}%{_datadir}/icons/hicolor/scalable/apps/rumman.svg
install -d -m 0755 %{buildroot}%{_datadir}/rumman
install -m 0644 usr/share/rumman/rumman.py %{buildroot}%{_datadir}/rumman/rumman.py
install -m 0644 usr/share/rumman/rumman_i18n.py %{buildroot}%{_datadir}/rumman/rumman_i18n.py

install -d -m 0755 %{buildroot}%{_datadir}/gnome-shell/extensions/rumman-helper@rumman.app
cp -a usr/share/gnome-shell/extensions/rumman-helper@rumman.app/* \
  %{buildroot}%{_datadir}/gnome-shell/extensions/rumman-helper@rumman.app/
if [ -d "%{buildroot}%{_datadir}/gnome-shell/extensions/rumman-helper@rumman.app/schemas" ]; then
  glib-compile-schemas "%{buildroot}%{_datadir}/gnome-shell/extensions/rumman-helper@rumman.app/schemas"
fi

%files
%license LICENSE
%doc README.md
%attr(0755,root,root) %{_bindir}/rumman
%{_datadir}/applications/io.github.Rumman.desktop
%{_datadir}/metainfo/io.github.Rumman.metainfo.xml
%{_datadir}/icons/hicolor/scalable/apps/io.github.Rumman.svg
%{_datadir}/icons/hicolor/scalable/apps/rumman.svg
%{_datadir}/rumman/

%files gnome-helper
%license LICENSE
%{_datadir}/gnome-shell/extensions/rumman-helper@rumman.app/

%changelog
* Thu Dec 24 2026 Sadeem OS <saifdiv432@users.noreply.github.com> - 1.1.0-1
- Upgrade core to Rumman 0.6.1 (built-in Office/ODF/EPUB/HTML text & CSV extraction, same-format embedded image compression, 15s tool recheck, PeekCircle & DragWatcher improvements)
- Add automatic Flatpak LibreOffice (org.libreoffice.LibreOffice) detection and conversion support
- Guard ZIP timestamps before 1980 in package_compress, migrate unix signals to GLibUnix.signal_add, and detect system RPM paths in --diagnose
- Recommend qpdf, pngquant, ghostscript, and pandoc for complete PDF, PNG, and Markdown support

* Sun Nov 29 2026 Sadeem OS <saifdiv432@users.noreply.github.com> - 1.0.0-1
- Initial standalone RPM release (v1.0.0) with split rumman and rumman-gnome-helper packages
