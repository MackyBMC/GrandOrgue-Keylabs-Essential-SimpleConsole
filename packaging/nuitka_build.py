"""One build script for all platforms (Nuitka, standalone folder - what the installers / AppImage / .app wrap).

    python packaging/nuitka_build.py            ->  dist/KeyLabGrandOrgueBridge/ (run it, or wrap it with installer.iss / AppImage / dmg)
    python packaging/nuitka_build.py --onefile  ->  single file (slower start, more antivirus false positives: not for releases)

Requires:  pip install -r requirements.txt -r requirements-build.txt     (+ a C compiler: MSVC / MinGW on Windows, gcc on Linux, Xcode tools on macOS)
CHANGELOG
2026-12-18  Bundles the libraries the program loads by name (pycaw, comtypes, psutil, PyAudioWPatch, numpy): Nuitka cannot see importlib.import_module() calls, so the portable / installed build had no audio mixer ("needs the pycaw package") and no audio spectrum / scope (v2.1.1-14).
2026-12-18  Build includes copyright_notice, TERMS_OF_USE.txt and docs/COPYRIGHT_AND_USE.md (v2.1.1-13).
2026-12-03  Build includes recent_files (v2.1.1-10).
2026-12-03  Build includes fast_xml (v2.1.1-09).
2026-12-03  Build includes key_hud (v2.1.1-04).
2026-11-29  Build includes score_keys (v2.0.9-102).
2026-12-01  Build includes colour_wheel (v2.0.9-112).
2026-11-29  Build includes dock_cues, dock_helper (v2.0.9-106).
2026-11-29  Build includes key_tips (v2.0.9-104).
2026-11-29  Build includes key_editor (v2.0.9-101).
2026-11-29  Build includes pitch_spin.
2026-11-29  Build includes cursor_theme.
2026-11-29  Build includes the midi_stave module solfa_entry.
2026-11-28  Build includes the midi_stave modules layouts and layout_editor.
2026-11-28  Build includes the new midi_stave module tool_cursors.
2.0.0  New (replaces the 1.0 hand-run command line).
"""
import importlib.util
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from version import APP_NAME, APP_VERSION, APP_VERSION_NUMERIC, COPYRIGHT  # noqa: E402

onefile = "--onefile" in sys.argv
args = [
    sys.executable, "-m", "nuitka",
    "--onefile" if onefile else "--standalone",
    "--enable-plugin=pyside6",
    "--assume-yes-for-downloads",
    "--output-dir=" + os.path.join(ROOT, "dist"),
    "--output-filename=KeyLabGrandOrgueBridge" + (".exe" if sys.platform == "win32" else ""),
    f"--product-name={APP_NAME}", f"--product-version={APP_VERSION_NUMERIC}", f"--file-version={APP_VERSION_NUMERIC}",
    "--company-name=Basil Mc Helm",
    f"--copyright={COPYRIGHT}",
    # the program imports its stave-editor modules by bare name: tell Nuitka about them
    "--include-package=keylab_bridge",
    "--include-package=gui",
    *[f"--include-module={m}" for m in ("translations", "copyright_notice", "cursor_theme", "colour_wheel", "recent_files", "key_tips", "dock_cues", "dock_helper", "flow_layout", "fluid_columns", "sheet_images", "take_preview", "audio_mixer", "mixer_panel", "polish", "themes", "themes_ui", "lastdir", "go_midi_setup", "solfa",
                                        "core", "render", "engrave_job", "fast_xml", "chrome", "roll_window", "track_panel", "quant_tools", "midi_stave", "project", "sessionmeta", "score_widgets", "roll_widgets", "stave_dialogs", "tool_cursors", "pitch_spin", "key_editor", "key_hud", "score_keys", "layouts", "layout_editor", "solfa_entry", "stave_station", "tempo_control", "lcd_float", "transport_widget", "audio_tap")],
    "--include-package=music21", "--include-package-data=music21",
    "--include-package=verovio", "--include-package-data=verovio",
    "--include-package=qtawesome", "--include-package-data=qtawesome",
    "--include-package=mido", "--include-package=rtmidi",
    "--nofollow-import-to=pytest,tkinter,scipy,IPython",
    "--python-flag=no_site",
]
# Libraries the program loads through importlib.import_module() (audio_mixer.py, audio_tap.py): Nuitka does not see those, so name them here.
if importlib.util.find_spec("numpy") is not None:
    args.append("--include-module=numpy")
if sys.platform == "win32":
    for _library in ("pycaw", "comtypes", "psutil", "pyaudiowpatch"):
        if importlib.util.find_spec(_library) is not None:
            args.append(f"--include-package={_library}")
        else:
            print(f"warning: {_library} is not installed: its feature (audio mixer / spectrum) will be missing from this build")
if sys.platform == "win32":
    args += ["--windows-console-mode=attach"]
    if os.path.exists(os.path.join(ROOT, "assets", "app.ico")):
        args += ["--windows-icon-from-ico=" + os.path.join(ROOT, "assets", "app.ico")]
elif sys.platform == "darwin":
    args += ["--macos-create-app-bundle", f"--macos-app-name={APP_NAME}", f"--macos-app-version={APP_VERSION}"]
    if os.path.exists(os.path.join(ROOT, "assets", "app.icns")):
        args += ["--macos-app-icon=" + os.path.join(ROOT, "assets", "app.icns")]
for name in ("config.yaml", "LICENSE", "TERMS_OF_USE.txt", "THIRD_PARTY_NOTICES.md", "CHANGELOG.md"):
    if os.path.exists(os.path.join(ROOT, name)):
        args += [f"--include-data-files={os.path.join(ROOT, name)}={name}"]
if os.path.exists(os.path.join(ROOT, "docs", "COPYRIGHT_AND_USE.md")):
    args += [f"--include-data-files={os.path.join(ROOT, 'docs', 'COPYRIGHT_AND_USE.md')}=docs/COPYRIGHT_AND_USE.md"]
if os.path.exists(os.path.join(ROOT, "docs", "ORGAN_FAQ.md")):
    args += [f"--include-data-files={os.path.join(ROOT, 'docs', 'ORGAN_FAQ.md')}=docs/ORGAN_FAQ.md"]
args.append(os.path.join(ROOT, "keylab_go_bridge.py"))
print(" ".join(args))
sys.exit(subprocess.call(args, cwd=ROOT, env={**os.environ, "PYTHONPATH": os.pathsep.join([ROOT, os.path.join(ROOT, "midi_stave")])}))
