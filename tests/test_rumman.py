#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Unit & integration tests for Rumman and rumman-gnome-helper."""

import json
import os
import py_compile
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
import xml.etree.ElementTree as ET

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RUMMAN_DIR = os.path.join(REPO_ROOT, "usr/share/rumman")
EXT_DIR = os.path.join(REPO_ROOT, "usr/share/gnome-shell/extensions/rumman-helper@rumman.app")
if RUMMAN_DIR not in sys.path:
    sys.path.insert(0, RUMMAN_DIR)

import rumman


class TestRummanPackagingAndDesktopSafety(unittest.TestCase):
    def test_shell_launcher_and_python_compile(self):
        launcher = os.path.join(REPO_ROOT, "usr/bin/rumman")
        self.assertTrue(os.access(launcher, os.X_OK))
        res = subprocess.run(["sh", "-n", launcher], capture_output=True, text=True)
        self.assertEqual(res.returncode, 0, res.stderr)
        with tempfile.NamedTemporaryFile(suffix=".pyc") as tmp:
            py_compile.compile(os.path.join(RUMMAN_DIR, "rumman.py"), cfile=tmp.name, doraise=True)

    def test_kde_non_gnome_safety_for_extension_settings(self):
        with mock.patch("rumman.Gio.SettingsSchemaSource.get_default", return_value=None):
            self.assertIsNone(rumman._enable_extension_for_next_login())
        with mock.patch.dict(os.environ, {"XDG_CURRENT_DESKTOP": "KDE", "XDG_SESSION_TYPE": "wayland"}):
            self.assertTrue(rumman._wants_layer_shell())
        with mock.patch.dict(os.environ, {"XDG_CURRENT_DESKTOP": "GNOME", "XDG_SESSION_TYPE": "wayland"}):
            self.assertFalse(rumman._wants_layer_shell())

    def test_gnome_helper_extension_esm_syntax_and_metadata(self):
        meta_path = os.path.join(EXT_DIR, "metadata.json")
        with open(meta_path, "r", encoding="utf-8") as fp:
            meta = json.load(fp)
        self.assertEqual(meta["uuid"], "rumman-helper@rumman.app")
        self.assertIn("51", meta["shell-version"])

        js_files = sorted(f for f in os.listdir(EXT_DIR) if f.endswith(".js"))
        self.assertTrue(len(js_files) >= 4)
        allowed = (
            "resource:///org/gnome/shell/",
            "resource:///org/gnome/Shell/",
            "Typelib file for namespace",
        )
        for fn in js_files:
            p = os.path.join(EXT_DIR, fn)
            r = subprocess.run(["gjs", "-m", p], capture_output=True, text=True, timeout=10)
            err = (r.stderr + "\n" + r.stdout).strip()
            self.assertNotIn("SyntaxError", err)
            self.assertNotIn("Failed to parse module", err)
            if r.returncode != 0:
                self.assertTrue(any(tok in err for tok in allowed), f"Unexpected GJS error in {fn}: {err}")

    def test_desktop_metainfo_icons_spec_and_license(self):
        with open(os.path.join(REPO_ROOT, "usr/share/applications/io.github.Rumman.desktop"), "r", encoding="utf-8") as fp:
            desk = fp.read()
        self.assertIn("Exec=/usr/bin/rumman %F", desk)
        self.assertIn("Icon=io.github.Rumman", desk)

        self.assertTrue(ET.parse(os.path.join(REPO_ROOT, "usr/share/metainfo/io.github.Rumman.metainfo.xml")).getroot() is not None)
        for svg_name in ("io.github.Rumman.svg", "rumman.svg"):
            svg = os.path.join(REPO_ROOT, "usr/share/icons/hicolor/scalable/apps", svg_name)
            self.assertTrue(ET.parse(svg).getroot().tag.endswith("svg"))

        with open(os.path.join(REPO_ROOT, "rumman.spec"), "r", encoding="utf-8") as fp:
            spec = fp.read()
        for tok in ("GPL-3.0-or-later", "%package gnome-helper", "Requires:       gnome-shell", "gtk4-layer-shell", "%license LICENSE"):
            self.assertIn(tok, spec)
        with open(os.path.join(REPO_ROOT, "LICENSE"), "r", encoding="utf-8") as fp:
            self.assertIn("Version 3, 29 June 2007", fp.read())

    def test_flatpak_libreoffice_detection_and_command_construction(self):
        rumman.Tools._found.clear()
        rumman.Tools._retry_at.clear()
        with mock.patch("rumman.shutil.which", side_effect=lambda name: "/usr/bin/flatpak" if name == "flatpak" else None), \
             mock.patch(
                 "rumman.subprocess.run",
                 return_value=subprocess.CompletedProcess(["flatpak"], 0, stdout="", stderr=""),
             ):
            so = rumman.Tools.soffice()
            self.assertEqual(so, "flatpak:org.libreoffice.LibreOffice")
            self.assertEqual(rumman.doc_backend("docx", "PDF"), "office")

        with tempfile.TemporaryDirectory() as tmp:
            src = os.path.join(tmp, "sample.docx")
            with open(src, "wb") as f:
                f.write(b"PK\x03\x04")
            job = rumman.Job([src], mock.MagicMock(label="PDF"), {"where": "next"})
            captured = {}

            def fake_run_cmd(_job, argv):
                captured["argv"] = list(argv)
                outdir_idx = argv.index("--outdir")
                outdir = argv[outdir_idx + 1]
                with open(os.path.join(outdir, "sample.pdf"), "wb") as out_f:
                    out_f.write(b"%PDF-1.4\n")

            with mock.patch.object(rumman.Tools, "soffice", return_value="flatpak:org.libreoffice.LibreOffice"), \
                 mock.patch("rumman.shutil.which", return_value="/usr/bin/flatpak"), \
                 mock.patch("rumman.run_cmd", side_effect=fake_run_cmd):
                out_pdf = rumman.office_convert(job, src, "PDF")

            self.assertTrue(os.path.isfile(out_pdf))
            self.assertEqual(captured["argv"][:2], ["/usr/bin/flatpak", "run"])
            self.assertIn("org.libreoffice.LibreOffice", captured["argv"])
            self.assertIn("--headless", captured["argv"])
            self.assertIn(f"--filesystem={os.path.abspath(tmp)}:rw", captured["argv"])

    def test_builtin_office_extract_and_pre1980_zip_compression_guard(self):
        import zipfile
        with tempfile.TemporaryDirectory() as tmp:
            docx_path = os.path.join(tmp, "hello.docx")
            with zipfile.ZipFile(docx_path, "w") as zf:
                zf.writestr(
                    "word/document.xml",
                    '<?xml version="1.0" encoding="UTF-8"?>'
                    '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
                    '<w:body><w:p><w:r><w:t>Hello Rumman مرحباً</w:t></w:r></w:p></w:body></w:document>',
                )
            job = rumman.Job([docx_path], mock.MagicMock(label="TXT"), {"where": "next"})
            out_txt = rumman.office_extract(job, docx_path, "TXT")
            with open(out_txt, "r", encoding="utf-8") as f:
                self.assertIn("Hello Rumman مرحباً", f.read())

            # Verify pre-1980 ZIP timestamp guard inside package_compress
            with open(os.path.join(RUMMAN_DIR, "rumman.py"), "r", encoding="utf-8") as fp:
                src_code = fp.read()
            self.assertIn("info.date_time[0] >= 1980", src_code)
            self.assertIn("GLibUnix", src_code)


if __name__ == "__main__":
    unittest.main()
