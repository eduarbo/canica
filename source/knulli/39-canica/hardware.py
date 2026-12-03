#!/usr/bin/env python3
"""Cut the console pictures in hardware/ out of Szymon Kulak's NSO-style system icons; see hardware/README.md.

    python3 -B hardware.py PROJECT_FILES NSO_CONTROLLERS

PROJECT_FILES holds the GIMP projects (`project files/<name>.xcf`) of szymon-kulak/es-de-moderntheme-nsoicons
at SOURCE_COMMIT, and NSO_CONTROLLERS the pictures (`_inc/systems/controllers/<name>.png`) of
anthonycaccese/nso-menu-interpreted-es-de at NSO_COMMIT; each file is checked against its SHA-256 below. A
picture keeps the project's layers above the title (they start above row 540 and are not full-canvas
backgrounds) on transparency, cropped to their outline and fitted in 256 x 256, as the cards draw it. Only
layers drawn from NSO Menu Interpreted are used: Kulak's Dreamcast is a stock render, so Dreamcast comes from
NSO's own picture, and Cave Story (a game sprite) has none. The theme reads a personal picture first (layout.py).
"""
import hashlib
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE_COMMIT = "e43b077f0238d7a6304431293461565c6ccde7c3"
NSO_COMMIT = "fdf8858fce9792f5f4380e50f3c4c0907817b16c"
TOP, SIDE, CANVAS = 540, 256, 800
# Canica system theme -> Kulak project; several systems share one console
SOURCES = {name: name for name in (
    "arcade", "atari2600", "atarilynx", "fds", "gamegear", "gb", "gba", "gbc", "mame",
    "mastersystem", "megadrive", "n64", "nds", "neogeo", "nes", "ngpc", "pc", "pcengine", "pico8", "ports", "psx",
    "sega32x", "segacd", "snes", "wonderswan", "wonderswancolor")}
SOURCES.update({"auto-verticalarcade": "arcade", "pce-cd": "pcenginecd", "gzdoom": "doom", "prboom": "doom",
                "eduke32": "doom"})
# Systems cut from NSO Menu Interpreted's own picture: system -> (controllers/<name>.png, SHA-256)
NSO = {"dreamcast": ("dreamcast", "ae322b0242d036cf098c1f5e5e8fd9e3fd199e3f27840cc0b29b940c19d6485a")}
# Duke Nukem 3D gets the Doom monitor with its screen dark instead of Doom's (canvas pixels, inclusive)
BLANK = {"eduke32": ("#0d0f12", (241, 160, 558, 397))}
SHA256 = {
    "arcade": "8d4ec2400266f449476aca9d216f5d9e27106d30a5bc3304eefafc67c4fb9fb9",
    "atari2600": "86ac1e76b222a1b98ee7dd2e726aee22bb51de8caa38233059656000b3616db8",
    "atarilynx": "575e631788f6f91e34273cb7ae563057b0a6de5915abb9cdef0ae469b1a29c7e",
    "doom": "657e1309a9744b304149d706a945ed7736dab9f5d81bf55d820b427b4edf5ed9",
    "fds": "40776df36159395c3470fc97b7813e5ace918b463c9091e1e8e5a75c5394a682",
    "gamegear": "1234997971e55b7bed6f6fe00bea51d2570e08c15452ada7248a56390c1420a7",
    "gb": "dd52db0e65e1c4b3969547070bc7f95bcc74295973fd9ac8487510cdce59265b",
    "gba": "3e3b40d8b178714eebf890759fb78a62bc9ae34b8a06489f5a263eed3957b0e1",
    "gbc": "bac5175910a2c209d35be5ef4539de7d6c7728d700c1418e190e47383f8d0999",
    "mame": "2090d35245e66aec575d7269fc5e6cf95ec9732dbd44eaefc20e0e13bfcacab8",
    "mastersystem": "29b98ea17c31ddb91a4e380ad6db23494a714a092512d41a493a76cd4f50798d",
    "megadrive": "d54e13d2af6cb9b9e1d582bc7be9b5472bc5aadb43af14518fb4dda2e9543ca6",
    "n64": "9d139df89b030c746d23b47f5bc9d3bb72d8a2c1dd7bd264ae3aa3c6000f88dc",
    "nds": "b6810b7e110921a0e3c1246fda802aa56d473d6bd4ed2e516991f0812662a62c",
    "neogeo": "4dc002eb91d6ebc8b6ea846b5f4a75a7051e2b33d4a4c6bd17d66b4587f3b160",
    "nes": "fdafbb6081accc116a89b3de3d56b737f7a3e6e7162a379814237317a358344a",
    "ngpc": "5282d0f7894421d9a0a0484707f3882173617a3f7198d5107e9169de990bf0c0",
    "pc": "8362f7433572837ef476e9f42be29bc6b0f6feeba65ef83474cae63332ffb9e4",
    "pcengine": "94829f886ac6286ba90a5db23d3e925ce029cb54a1358b784ef8ff56c49caf2a",
    "pcenginecd": "ce0b3e427ce1d223356eb4cc7db3a9fdc432b0d52390b8a7776c9958b27d89db",
    "pico8": "254f8a040e1fe12a73f86c1c2c8fdb750c75b1710c3edf37971b84daa078e131",
    "ports": "5ce94939e6af320b800b8b9fe94d57f41d02b071d1f7e34c61faaacd4d80a084",
    "psx": "ace69397f30cbf040819ff0b8bd920721ca47d02ef0b90bf917eceb387c730a3",
    "sega32x": "21a193263a82140d8ad47e6b912b3cf968284613882a5f7552064cb60ea3bac7",
    "segacd": "6d66a14030658388788ca4f22615a8657f9ee7392d7e258c4a720d296256f388",
    "snes": "bcb2ebd8d9004322ae88b6353013504792d3448e1aeeffc2e0dc77a92439e0bf",
    "wonderswan": "9157fd4aba677631068be763413ca4d287e4b2b61115f9cc1cb4a64a76489b98",
    "wonderswancolor": "0570002d200584406bbece025baee118c4603487dfaa6716ba730d6328d5c565",
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def layers(path):
    out = subprocess.run(["magick", "identify", "-format", "%p %w %h %Y\n", str(path)],
                         check=True, capture_output=True, text=True).stdout
    for line in out.splitlines():
        index, width, height, top = map(int, line.split())
        yield index, width, height, top


FINISH = ["-trim", "+repage", "-resize", "%dx%d" % (SIDE, SIDE), "-depth", "8", "-strip",
          "-define", "png:exclude-chunks=date,time"]


def cut(project, target, blank=None):
    keep = [i for i, w, h, top in layers(project) if (w, h) != (CANVAS, CANVAS) and top < TOP]
    if not keep:
        raise SystemExit("%s: no console layer above row %d" % (project.name, TOP))
    cmd = ["magick", "-size", "%dx%d" % (CANVAS, CANVAS), "xc:none"]
    cmd += ["%s[%d]" % (project, i) for i in keep]
    cmd += ["-background", "none", "-layers", "flatten"]
    if blank:
        color, box = blank
        cmd += ["-fill", color, "-draw", "rectangle %d,%d %d,%d" % box]
    cmd += ["-crop", "%dx%d+0+0" % (CANVAS, TOP), "+repage"] + FINISH + ["PNG32:" + str(target)]
    subprocess.run(cmd, check=True)


def fit(picture, target):
    subprocess.run(["magick", str(picture), "-background", "none"] + FINISH + ["PNG32:" + str(target)], check=True)


def main(folder, controllers):
    folder, controllers = Path(folder), Path(controllers)
    wrong = [name for name in sorted(set(SOURCES.values()))
             if digest(folder / (name + ".xcf")) != SHA256.get(name)]
    wrong += [name for name, sha in sorted(NSO.values()) if digest(controllers / (name + ".png")) != sha]
    if wrong:
        raise SystemExit("not the files of %s / %s: %s" % (SOURCE_COMMIT, NSO_COMMIT, ", ".join(wrong)))
    out = HERE / "hardware"
    with tempfile.TemporaryDirectory() as temp:
        for system in sorted(set(SOURCES) | set(NSO)):
            made = Path(temp) / (system + ".png")
            if system in NSO:
                fit(controllers / (NSO[system][0] + ".png"), made)
            else:
                cut(folder / (SOURCES[system] + ".xcf"), made, BLANK.get(system))
            (out / made.name).write_bytes(made.read_bytes())
    print("%d console pictures in %s" % (len(SOURCES) + len(NSO), out))


if __name__ == "__main__":
    main(*sys.argv[1:])
