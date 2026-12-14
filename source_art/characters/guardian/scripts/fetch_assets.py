"""Gets the guardian build's approved downloads into source_art/characters/guardian/_cache/
(gitignored) and checks every file. The list is exactly the one approved in
docs/design/guardians/guardian_production_BRIEF.md ("Downloads"); add nothing without Kiran's OK.

Run from the repo root:  python -I source_art/characters/guardian/scripts/fetch_assets.py [--ual-from <folder>]

- Each item goes into its own folder under _cache/downloads/; nothing is ever run from there.
- Hashes: MPFB's sha256 and Poly Haven's md5 are published; every file's sha256 is recorded in
  downloads.lock.json (next to this script, committed) and checked on every later run.
- Zips are extracted into _cache/packs/<item>/, refusing any member that points outside it.
- The UAL clips (CC0) come from quaternius.itch.io as a manual download (UAL1 and UAL2 Standard):
  put them in a folder and pass it with --ual-from once; later runs check them against the lock.
"""
import hashlib
import json
import os
import shutil
import sys
import urllib.request
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(os.path.dirname(HERE), "_cache")
LOCK = os.path.join(HERE, "downloads.lock.json")
AGENT = {"User-Agent": "guardian-asset-fetch/1.0"}

FILES = [  # (folder, file name, url, size, sha256 or None, extract)
    ("mpfb", "add-on-mpfb-v2.0.18.zip",
     "https://extensions.blender.org/download/sha256:c075b3e9b94b8e5556a5f03f4653602d02ea306de08126e8f55ed6dee28a2dad/add-on-mpfb-v2.0.18.zip",
     45956992, "c075b3e9b94b8e5556a5f03f4653602d02ea306de08126e8f55ed6dee28a2dad", False),
    ("makehuman_system_assets", "makehuman_system_assets_cc0.zip",
     "https://files.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip",
     280737770, None, True),
    ("ambientcg_Rope001", "Rope001_2K-JPG.zip", "https://ambientcg.com/get?file=Rope001_2K-JPG.zip", 12187172, None, True),
]
POLYHAVEN = ["japanese_cedar_planks", "hinoki_planks", "rusty_metal_02", "rust_coarse_01", "brown_leather", "rough_linen", "hessian_230"]
POLYHAVEN_MAPS = [("nor_gl", "jpg"), ("arm", "jpg"), ("Displacement", "png")]  # 2K; colour skipped (scans feed normal/roughness only)
UAL_FILES = ["UAL1_Standard.glb", "UAL1_Standard_RM.glb", "UAL2_Standard.glb", "UAL2_Standard_RM.glb", "Mannequin_F.glb", "ual_bonemap.tres"]


def digest(path, algo="sha256"):
    h = hashlib.new(algo)
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def check(key, path, size, sha256, md5):
    got = os.path.getsize(path)
    if got != size:
        sys.exit(f"{key}: {got} bytes, expected {size}; delete it and run again")
    if md5 and digest(path, "md5") != md5:
        sys.exit(f"{key}: md5 does not match the publisher's")
    if sha256 and digest(path) != sha256:
        sys.exit(f"{key}: sha256 does not match")


def fetch(lock, folder, name, url, size, sha256=None, md5=None):
    """Downloads url to _cache/downloads/<folder>/<name> unless a checked copy is already there."""
    key = f"downloads/{folder}/{name}"
    path = os.path.join(CACHE, "downloads", folder, name)
    want = sha256 or lock.get(key, {}).get("sha256")
    if os.path.exists(path):
        check(key, path, size, want, md5)
        print("ok  ", key)
    else:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        part = path + ".part"
        with urllib.request.urlopen(urllib.request.Request(url, headers=AGENT), timeout=60) as r, open(part, "wb") as f:
            shutil.copyfileobj(r, f, 1 << 20)
        check(key, part, size, want, md5)
        os.replace(part, path)
        print("got ", key, f"{size / 1e6:.1f} MB")
    lock[key] = {"url": url, "size": size, "sha256": want or digest(path)} | ({"md5": md5} if md5 else {})
    return path


def extract(zip_path, folder):
    dest = os.path.realpath(os.path.join(CACHE, "packs", folder))
    if os.path.isdir(dest) and os.listdir(dest):
        return
    os.makedirs(dest, exist_ok=True)
    with zipfile.ZipFile(zip_path) as z:
        for member in z.infolist():
            target = os.path.realpath(os.path.join(dest, member.filename))
            if os.path.commonpath([dest, target]) != dest:
                sys.exit(f"{zip_path}: refusing {member.filename!r} (outside the pack folder)")
        z.extractall(dest)
    print("unzipped", os.path.relpath(dest, CACHE))


def main():
    lock = json.load(open(LOCK, encoding="utf-8")) if os.path.exists(LOCK) else {}
    for folder, name, url, size, sha256, unzip in FILES:
        path = fetch(lock, folder, name, url, size, sha256=sha256)
        if unzip:
            extract(path, folder)
    for asset in POLYHAVEN:
        req = urllib.request.Request(f"https://api.polyhaven.com/files/{asset}", headers=AGENT)
        with urllib.request.urlopen(req, timeout=60) as r:
            files = json.load(r)
        for map_name, fmt in POLYHAVEN_MAPS:
            entry = files[map_name]["2k"][fmt]
            fetch(lock, f"polyhaven_{asset}", os.path.basename(entry["url"]), entry["url"], entry["size"], md5=entry["md5"])
    ual = os.path.join(CACHE, "ual")
    source = sys.argv[sys.argv.index("--ual-from") + 1] if "--ual-from" in sys.argv else None
    for name in UAL_FILES:
        key, dst = f"ual/{name}", os.path.join(ual, name)
        if not os.path.exists(dst):
            if source is None or not os.path.exists(os.path.join(source, name)):
                sys.exit(f"{key}: missing; download UAL1/UAL2 Standard from quaternius.itch.io and pass --ual-from <folder>")
            os.makedirs(ual, exist_ok=True)
            shutil.copy2(os.path.join(source, name), dst)
        if key in lock and digest(dst) != lock[key]["sha256"]:
            sys.exit(f"{key}: sha256 does not match")
        lock[key] = {"url": "https://quaternius.itch.io (UAL 1 + 2 Standard, CC0)", "size": os.path.getsize(dst), "sha256": digest(dst)}
        print("ok  ", key)
    with open(LOCK, "w", encoding="utf-8", newline="\n") as f:
        json.dump(dict(sorted(lock.items())), f, indent=1)
        f.write("\n")
    print("all checked:", len(lock), "files; lock:", os.path.relpath(LOCK))


if __name__ == "__main__":
    main()
