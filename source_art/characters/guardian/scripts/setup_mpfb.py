"""Installs the MakeHuman system assets pack into the build profile's MPFB, with MPFB's own operator.

    python -I source_art/characters/guardian/scripts/blender_run.py source_art/characters/guardian/scripts/setup_mpfb.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gkit import mpfb  # noqa: E402

import bpy  # noqa: E402

PACK = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "_cache", "downloads",
                    "makehuman_system_assets", "makehuman_system_assets_cc0.zip")

svc = mpfb.services()
if not svc.AssetService.system_assets_pack_is_installed():
    bpy.ops.mpfb.load_pack(filepath=PACK)
    svc.AssetService.rescan_pack_metadata()
assert svc.AssetService.system_assets_pack_is_installed(), "system assets pack did not install"
print("MPFB user data:", svc.LocationService.get_user_data())
print("packs:", svc.AssetService.get_pack_names())
