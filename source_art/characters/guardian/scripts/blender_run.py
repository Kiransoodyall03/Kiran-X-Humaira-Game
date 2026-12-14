"""Runs a guardian build script in Blender 5.2 with the build's own Blender profile.

    python -I source_art/characters/guardian/scripts/blender_run.py <script.py> [script args...]
    python -I source_art/characters/guardian/scripts/blender_run.py --install-mpfb

The profile lives in source_art/characters/guardian/_cache/blender_profile (gitignored), so MPFB
and its assets never touch your own Blender setup. First run fetch_assets.py, then --install-mpfb,
then setup_mpfb.py. Set BLENDER to the blender executable if it isn't D:\\Blender\\blender.exe.
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(os.path.dirname(HERE), "_cache")
PROFILE = os.path.join(CACHE, "blender_profile")
MPFB_ZIP = os.path.join(CACHE, "downloads", "mpfb", "add-on-mpfb-v2.0.18.zip")
BLENDER = os.environ.get("BLENDER", r"D:\Blender\blender.exe")


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    os.makedirs(PROFILE, exist_ok=True)
    env = dict(os.environ, BLENDER_USER_RESOURCES=PROFILE)
    if sys.argv[1] == "--install-mpfb":
        cmd = [BLENDER, "--command", "extension", "install-file", "-r", "user_default", "-e", MPFB_ZIP]
    else:
        script = os.path.abspath(sys.argv[1])
        cmd = [BLENDER, "--background", "--factory-startup", "--python-exit-code", "1", "--python", script, "--", *sys.argv[2:]]
    sys.exit(subprocess.call(cmd, env=env))


if __name__ == "__main__":
    main()
