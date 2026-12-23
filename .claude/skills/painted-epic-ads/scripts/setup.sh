#!/usr/bin/env bash
# usage: setup.sh WORKDIR   -> WORKDIR/bl (venv with Blender as a Python module) and WORKDIR/cache
set -euo pipefail; W=${1:?work folder}; mkdir -p "$W/cache"; [ -d "$W/bl" ] || python3 -m venv "$W/bl"
"$W/bl/bin/pip" -q install numpy scipy scikit-image opencv-python-headless
"$W/bl/bin/pip" -q install bpy || "$W/bl/bin/pip" -q install bpy --extra-index-url https://download.blender.org/pypi/
"$W/bl/bin/python" -c "import bpy, cv2, skimage, scipy; print('ready: Blender', bpy.app.version_string)"; command -v ffmpeg >/dev/null || echo 'ffmpeg is missing: install it'
