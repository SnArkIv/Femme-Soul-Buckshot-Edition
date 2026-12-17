"""Build a private copy of Femme Soule Edition from the two local Steam installs."""
from pathlib import Path
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import winreg
import zipfile

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "Cache"
LOCAL = ROOT / "Local"
HASHES = {
    "exe": "df2f8a31bd469438a1a29f831945ccea7b26963ab735f73b32936792207b1663",
    "pak": "ca7d011bf31c0a6f2dbc0bf3ceec4f860f0b932edf7d51c80855aa8f20b9090d",
    "ucas": "fdfec74b607ebe003a5fb0a2b02e4a540f3f6fb59353af36120ddcb2974dd293",
    "utoc": "00c693216ea657fa7c85bc3e63359ff469732ec37c39747533037f641e71d212",
}


def digest(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def steam_libraries():
    roots = [Path(os.environ["ProgramFiles(x86)"]) / "Steam"]
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam") as key:
            roots.insert(0, Path(winreg.QueryValueEx(key, "SteamPath")[0]))
    except OSError:
        pass
    for root in roots:
        yield root / "steamapps"
        index = root / "steamapps/libraryfolders.vdf"
        if index.exists():
            paths = re.findall(r'"path"\s+"([^"]+)"', index.read_text(encoding="utf8"))
            for path in paths:
                yield Path(path.replace("\\\\", "\\")) / "steamapps"


def locate(app_id, relative):
    for folder in dict.fromkeys(steam_libraries()):
        manifest = folder / f"appmanifest_{app_id}.acf"
        if not manifest.is_file():
            continue
        match = re.search(r'"installdir"\s+"([^"]+)"', manifest.read_text(encoding="utf8"))
        if match:
            path = folder / "common" / match[1] / relative
            if path.is_file():
                return path
    print(f"Steam app {app_id} not found. Enter the game folder containing {relative}.")
    return Path(input("> ").strip().strip('"')) / relative


def dependencies(tools):
    lock = json.loads((ROOT / "dependencies.json").read_text())
    for name, entry in lock.items():
        archive = CACHE / name
        if not archive.exists() or digest(archive) != entry["sha256"]:
            print("Downloading", name, flush=True)
            partial = tools / (name + ".part")
            subprocess.run(["curl.exe", "-fsSL", "--retry", "3", entry["url"],
                            "-o", str(partial)], check=True)
            if digest(partial) != entry["sha256"]:
                raise ValueError("SHA-256 mismatch: " + name)
            partial.replace(archive)
        if name == "python.zip":
            continue
        if name.endswith(".tgz"):
            with tarfile.open(archive) as tar:
                tar.extractall(tools / name[:-4], filter="data")
        else:
            with zipfile.ZipFile(archive) as package:
                package.extractall(tools / ("vgm" if name == "vgm.zip" else "lib"))
    sys.path.insert(0, str(tools / "lib"))


def main():
    if LOCAL.exists():
        raise FileExistsError("Local already exists. Extract into a new folder.")
    game = locate(2835570, "Buckshot Roulette_windows/Buckshot Roulette.exe")
    pak = locate(4150720, "PUKEY_GODDESS_SHOT_TRICK/Content/Paks/PUKEY_GODDESS_SHOT_TRICK-Windows.pak")
    for path in [game, pak, pak.with_suffix(".utoc"), pak.with_suffix(".ucas")]:
        print("Checking", path)
        if digest(path) != HASHES[path.suffix[1:]]:
            raise ValueError(f"Unsupported build: {path.name}. See README.md.")
    if shutil.disk_usage(ROOT).free < 3 * 1024**3:
        raise OSError("At least 3 GiB free space required.")
    CACHE.mkdir(exist_ok=True)
    # Imported native libraries remain locked on Windows until Python exits.
    tools = Path(tempfile.mkdtemp(prefix="tools-", dir=CACHE))
    tools.mkdir(exist_ok=True)
    dependencies(tools)
    sys.path.insert(0, str(ROOT))
    from assets import extract
    from patch_game import build
    with tempfile.TemporaryDirectory(dir=CACHE) as directory:
        scratch = Path(directory)
        stage = scratch / "Local"
        stage.mkdir()
        extract(pak, tools, scratch, stage)
        print("Building the local copy...")
        build(game, stage)
        (stage / "ready.txt").write_text("FemmeSoule-1.1.1")
        stage.rename(LOCAL)


if __name__ == "__main__":
    main()
