"""Turns on MPFB inside a background Blender started by blender_run.py and hands back its services."""
import importlib

import addon_utils
import bpy

MODULE = "bl_ext.user_default.mpfb"


def enable():
    """Enables the MPFB extension (the build runs with --factory-startup) and returns its package."""
    if not addon_utils.check(MODULE)[1]:
        bpy.ops.preferences.addon_enable(module=MODULE)
    assert addon_utils.check(MODULE)[1], f"{MODULE} did not enable; run blender_run.py --install-mpfb first"
    return importlib.import_module(MODULE)


def services():
    """MPFB's service classes, e.g. services().HumanService."""
    enable()
    return importlib.import_module(MODULE + ".services")
