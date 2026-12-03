# Build the Canica frontend

[Install Canica 1.0.1](../../docs/canica-rg35xx-h.md) · [Watch it on the handheld](../../docs/canica-en-accion.md)

Use Git, Python 3, Bash and Docker with Linux ARM64 support. Start in an empty directory containing the original RG35XX H Scarab image. The commands check its digest, build the pinned frontend with the four firmware patches and assemble the manual installation kit. [Download the May 11 image](https://github.com/knulli-cfw/knulli-linux/releases/download/20260511/knulli-h700-rg35xx-h-scarab-20260511.img.gz)

```bash
(
set -eu
git clone -q --depth 1 --branch v1.0.1 https://github.com/eduarbo/canica.git canica
git clone -q --single-branch --branch main https://github.com/eduarbo/batocera-emulationstation.git frontend
git -C frontend checkout -q --detach 578b422b0e48f381b3c3917cd4fef40b58180700
scarab_patches=1f16d1a77df3c8f3432f0176117561f9c30c066d
git init -q firmware
git -C firmware remote add origin https://github.com/eduarbo/knulli-linux.git
git -C firmware fetch -q --depth 1 origin "$scarab_patches"
mkdir patches
git -C firmware archive "$scarab_patches:package/emulationstation/knulli-emulationstation" | tar -x -C patches
for patch in "$PWD"/patches/*.patch; do
    git -C frontend apply "$patch"
done
git -C frontend submodule update --init --recursive
git clone -q https://github.com/eduarbo/knulli-console-bundles.git tools
git -C tools checkout -q --detach 5942f8a9681d0cfcb52f4658f56d32b367bdcd69
image="$PWD/knulli-h700-rg35xx-h-scarab-20260511.img.gz"
python3 - "$image" <<'PY'
import hashlib, sys
h = hashlib.sha256()
with open(sys.argv[1], 'rb') as src:
    for data in iter(lambda: src.read(1024 * 1024), b''):
        h.update(data)
if h.hexdigest() != 'c28a96f88b07e3adb4ea76b9874cd18ae177ec216bec2dac87c68795fb81291c':
    sys.exit("Image does not match RG35XX H Scarab 20260511")
PY
unit=tools/units/07-es-api-events/install
mkdir bin
DOCKER_DEFAULT_PLATFORM=linux/arm64 bash "$unit/build/build-es.sh" "$image" "$PWD/frontend" "$PWD/bin"
bash canica/tools/canica/prepare-kit.sh tools bin/emulationstation canica-kit
)
```

The resulting frontend is `canica-kit/payload/emulationstation`, built from the same revision and patches as the one in the 1.0.1 kit, and the save adapter is `canica-kit/resume-emulatorlauncher`. The build writes a manifest. The same four patches are applied by Buildroot for the full H700 firmware. The compiler embeds a build timestamp, so your binary will not match the sealed one byte for byte; the kit’s binary is identified in the [1.0.1 inventory](../../docs/canica-rg35xx-h.md#reproduce-this-build).

## Install or remove a manual build

1. Copy `canica-kit` to `share/system/canica-kit`. Choose a stock theme and disable any existing service that replaces the frontend. Reboot if you changed services.
2. Over SSH, run `cd /userdata/system/canica-kit && bash install.sh`. This method uses **ES_PATCHED**. Keep this directory for rollback. The ready-made kit uses **CANICA**. Choose one installation method.
3. If you have the theme, copy `es-theme-canica` into `share/themes/` and select it in User Interface Settings. Install the included save adapter over SSH:

```sh
src=/userdata/system/canica-kit/resume-emulatorlauncher
(
  set -eu
  dest=/userdata/system/configs/emulationstation/resume/emulatorlauncher
  printf '%s  %s\n' 73554a3fd40de147ba17271fac45eabdfa4cea567b5b932bf8acfebab714492e "$src" | sha256sum -c -
  mkdir -p "$(dirname "$dest")"
  if [ -e "$dest" ] || [ -L "$dest" ]; then
    cmp -s "$src" "$dest" || { echo 'Existing adapter preserved. Compare the two versions.'; exit 1; }
  else
    cp "$src" "$dest"
    chmod 755 "$dest"
  fi
  test -x "$dest" && cmp -s "$src" "$dest" && echo 'Adapter ready'
)
```

To restore the previous frontend, select your previous theme, run `cd /userdata/system/canica-kit && bash rollback.sh` and reboot. If you installed the adapter manually, compare it with the kit’s copy before removing it. The packaged method also supplies the FN + START enable marker; a manual build needs the marker named by the theme while the service is active.

## Rebuild the theme and sealed archives

The 1.0.1 source archive from the [release](https://github.com/eduarbo/canica/releases/latest) reproduces the theme without a game library. The qualifying build used ImageMagick 7.1.2-29 and librsvg 2.62.3. Extract `canica-1.0.1-fuentes.zip` into a new directory. Run these commands from that directory with Python 3.9 or newer. Set `kit` to your original, checksum-verified handheld ZIP.

```sh
kit=/path/to/canica-1.0.1-rg35xx-h.zip
python3 -B knulli/39-canica/build.py output
python3 -B knulli/39-canica/validate.py output/canica-1.0.1.zip
unzip -p "$kit" share/system/canica/bin/emulationstation > nativo/emulationstation
python3 -B knulli/39-canica/release.py nativo output/canica-1.0.1.zip dist
```

The 1.0.1 check reproduced all three archives byte for byte. Repackaging uses the qualified ARM64 executable from the kit because the native compiler embeds a build timestamp. Expected SHA-256 values:

```text
3ae1257ea6bf2f5bd1c89d8983a495b459fdeebf69cd44d829c24bcc39cb6fe3  canica-1.0.1.zip
16a26b798a8dc9f4660671079470fcc00bdf76bfe67e59b179b5bb83ca4ebc70  canica-1.0.1-rg35xx-h.zip
0ca78c689a88288a2d99738c4a4977a7cba6a47fb7ee391d4526882aaa6869df  canica-1.0.1-fuentes.zip
```

## Build the installer for Tools

From this repository:

```sh
python3 -B tools/canica/installer/build.py 'Instalar Canica.sh'
```

This constructs the lightweight installer with its save adapter. To embed a privately supplied kit, add `--kit /path/to/canica-1.0.1-rg35xx-h.zip`. The packager recognizes every published kit, from RC27.1 to 1.0.1, by SHA-256. For a new kit, `python3 -B tools/canica/installer/admit.py NEW_KIT.zip PREVIOUS_KIT.zip` records which files it replaces; the installer follows that record back through every earlier kit, so any earlier Canica upgrades directly.

The installer checks the device model, firmware and original executable, stages files on the data partition, verifies them and enables Canica for the next boot. Running the installer again recovers an interrupted transaction. ROMs, saves and theme preferences stay in place. Physical testing used the reference RG35XX H card, upgraded release by release, and a card freshly flashed with the Scarab image, installed from Tools after its first boot.
