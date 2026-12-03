# Install Canica on the RG35XX H

[Home](../README.md) · [Feature gallery](canica-en-accion.md) · [Build from source](../tools/canica/README.md)

Use an **Anbernic RG35XX H**, **KNULLI Scarab for May 11, 2026**, and the **Canica 1.0.1 kit**. Canica runs locally with your own EmulationStation library. The kit supplies the patched frontend, theme and service; the installer adds the save adapter. [Download the kit](https://github.com/eduarbo/canica/releases/latest). Its theme and artwork are licensed under CC BY-SA 4.0 and its own code under the MIT License; the console logos and pictures it carries are CC BY-NC-SA 2.0.

## Install

1. **Prepare the card.** An RG35XX H already running this Scarab release can keep its installation. For a new card, follow KNULLI’s flashing instructions for this exact model and start the handheld once, so KNULLI finishes preparing the card. Canica 1.0.0 was tested on a card freshly flashed with this image. [RG35XX H image](https://github.com/knulli-cfw/knulli-linux/releases/download/20260511/knulli-h700-rg35xx-h-scarab-20260511.img.gz) · [KNULLI installation](https://knulli.org/play/install/)
2. **Copy the installer.** Download `canica-1.0.1-instalador.sh` from the [latest release](https://github.com/eduarbo/canica/releases/latest) and rename it `Instalar Canica.sh`: that single file holds everything. Or download `canica-1.0.1-rg35xx-h.zip` and copy it unopened beside the [lightweight installer](https://raw.githubusercontent.com/eduarbo/canica/main/tools/canica/Instalar%20Canica.sh), keeping both filenames.
3. **Put the file(s) in `share/roms/tools/`.** You can use the card’s data partition, `SHARE`, which Windows and macOS can open: put the card in your computer and open `roms/tools` there. Or enable **System Settings → Services → SAMBA** and connect to `smb://KNULLI/share` on a Mac or `\\KNULLI\share` on Windows. In that share, open `roms/tools`. SAMBA needs Wi-Fi, and on this Scarab release the RG35XX H does not connect to a router in WPA2/WPA3 mode ([KNULLI fix, not yet released](https://github.com/knulli-cfw/knulli-linux/pull/115)). In that case, use the data partition. [Transfer files to KNULLI](https://knulli.org/play/add-games/network-transfer/)
4. **Open Tools → Instalar Canica** and press **A**. If the tool is missing, open **START → Game Settings → Update Games Lists**. Wait for **“Canica is ready”** (**“Canica está listo”** on a console set to Spanish), then restart. A message naming an existing conflicting file or frontend service means it was preserved. After an interruption, run the same installer again.
5. **Select the theme.** In **START → User Interface Settings → Theme Set**, choose **es-theme-canica**. Under Theme Configuration, pick **Iris** or **Ámbar** (Amber). Leave the default grid size on **Automatic** to retain the system-specific layouts. The other settings control card size, video in the selected card, cover or screenshot priority, and animated or static console previews.
6. **Check one game.** Open a populated system. **Y** opens the word-completion keyboard. **A** starts the selected game. **X** opens save management or explains that the system saves internally. On an SSH connection, `knulli-services status canica` reports the service status.

## Bring your own ROMs

Keep the ROM directory and file types the stock system supports. A Game Boy game goes in `share/roms/gb/`, for example. Refresh the games list after copying it. For a first test, use a game that already launches on Scarab with its required BIOS or runtime in place. Canica uses that same emulator setup. An existing EmulationStation catalog can be reused. Normal directory scanning also finds games without a `gamelist.xml`; leave “Parse gamelists only” disabled for that case. [KNULLI game storage](https://knulli.org/play/add-games/)

| What you want | What your library supplies |
| --- | --- |
| Browse, search and play | A supported ROM in the correct system directory. Search uses game titles and offers word completions. |
| Recently Played, console history and Chef’s Picks | Play a game to start history. Mark games as favorites to populate Chef’s Picks. FN + START resumes the most recent game when the shortcut is enabled. |
| A moving preview | A playable video referenced by the game’s `<video>` field. Enable video on the selected card. |
| Game Boy colors or portrait screenshots | Reference a screenshot with `<image>` or `<titleshot>` in a `screenshots`, `snaps`, `screens` or `titleshots` directory inside the system folder. During installation, Canica makes a four-tone green copy of Game Boy stills for the card cache. Rerun the installer after adding media. Your source images, videos and gameplay keep their own colors. |
| Stars, cover art and detail text | Your own rating, artwork and description. A game can still launch with these fields empty. |
| Dated save slots and screenshots | Create a state on an emulator that supports it. X shows its available slots. In-game saves also work on systems with their own save mechanism. |
| Console logos | Included: the kit carries Art Book Next’s logos (CC BY-NC-SA 2.0). Your own transparent PNG in `share/decorations/canica/logos/<system-theme>.png` replaces one; for GBA use `gba.png`. A system without a logo shows its name. |
| Console pictures | Included for 32 systems: pictures from NSO Menu Interpreted, most cut from Szymon Kulak’s NSO-style system icons (CC BY-NC-SA 2.0, credited in the theme’s `art/hardware/README.md`). Your own transparent PNG in `share/decorations/canica/hardware/<system-theme>.png` replaces one or adds one for another system. |

Here is one ordinary catalog entry. The paths resolve relative to `share/roms/gb/gamelist.xml`. A video, favorite or rating can be added later.

```xml
<gameList>
  <game>
    <path>./Example.gb</path>
    <name>Example</name>
    <image>./media/screenshots/Example.png</image>
    <video>./media/videos/Example.mp4</video>
  </game>
</gameList>
```

## From the handheld to a TV with RomM

I use RomM as the shared library for my Anbernic and my TVs. Grout on the handheld handles synchronization. My custom TV launchers have their own game browser, so I can choose the same game from the sofa and continue a compatible save. RomM, Grout and the TV launchers run independently of the Canica installer. You can use every local library control with your own files and no RomM account. [RomM documentation](https://docs.romm.app/)

**What travels.** Save inside the game, exit so the emulator writes the file, and let the handheld finish syncing. On the TV, select the matching game and a launcher/core that supports that in-game save format. When returning to the handheld, let the newer save arrive before starting the game. For example, the TV adapters recognize supported Game Boy and Game Boy Color battery saves from Gambatte and standard SNES SRAM from Snes9x. They check the cartridge and expected save size before importing. Real-time-clock data and special-chip games need their own support. An emulator state can also depend on the exact core and build.

**Why A and X behave differently.** A recent local state can predate an in-game save that has just arrived from the TV. The adapter runs after the launcher’s game-start hooks and considers the local save history and, when available, Grout’s download record. A can preserve the newer in-game progress. X lets you deliberately restore an older compatible slot. [Save adapter source](../tools/canica/resume/emulatorlauncher)

## Reproduce this build

| Part | Exact input |
| --- | --- |
| Base system | RG35XX H Scarab `20260511` image, SHA-256 `c28a96f88b07e3adb4ea76b9874cd18ae177ec216bec2dac87c68795fb81291c` |
| Frontend | [EmulationStation `578b422`](https://github.com/eduarbo/batocera-emulationstation/tree/578b422) with the [four Scarab packaging patches](https://github.com/eduarbo/knulli-linux/tree/1f16d1a77df3c8f3432f0176117561f9c30c066d/package/emulationstation/knulli-emulationstation) |
| ARM64 build tools | [Bundle tools `5942f8a`](https://github.com/eduarbo/knulli-console-bundles/tree/5942f8a9681d0cfcb52f4658f56d32b367bdcd69) |
| Installer and save adapter | [1.0.1 recipe](https://github.com/eduarbo/canica/tree/v1.0.1/tools/canica) |
| Theme, artwork, engine and service | `canica-1.0.1-rg35xx-h.zip` · SHA-256 `16a26b798a8dc9f4660671079470fcc00bdf76bfe67e59b179b5bb83ca4ebc70` |

To compare the installed files over SSH, run the commands below. The manifest covers the frontend and packaged theme files. The last command checks the separately installed save adapter. If you deliberately kept a custom adapter, its hash will differ.

```sh
cd /userdata && sha256sum -c system/canica/SHA256SUMS
sha256sum /userdata/system/configs/emulationstation/resume/emulatorlauncher
# Save adapter: 73554a3fd40de147ba17271fac45eabdfa4cea567b5b932bf8acfebab714492e
```

On a card freshly flashed with the image above, the 1.0.0 installer ran from Tools after the first boot. All 449 inventory entries and the save adapter matched, and the service started Canica at each of three power-ons. 1.0.1 adds the console pictures and their credits to the theme, for 482 entries. Its engine and save adapter are the ones 1.0.0 and RC44 ran; the service differs only in the inventory digest it seals. In a test environment, the 1.0.1 installer upgraded an installation made by each published installer from RC31 to 1.0.0, and every file then matched its inventory. The reference handheld updated itself over the signed channel from RC44 to 1.0.0 and then to 1.0.1; all 482 entries and the save adapter matched.

The compiled frontend in this kit was built from the revision above, SHA-256 `52ea88619c82ef607da8fdca3d978357b304dfe0b3beab88eeff4c81bf890b6f`. The [source build guide](../tools/canica/README.md#rebuild-the-theme-and-sealed-archives) includes the verified commands and all three archive digests.

## Update

Canica checks a [signed channel](https://github.com/eduarbo/knulli-console-bundles#canica-kit-updates) on GitHub for new versions. By default it downloads a new version (about 7 MB), checks that it can install on your card and then asks before installing it. **START → Canica** installs an offered version and sets updates to ask, automatic or off. It never installs during a game. Updates need Wi-Fi; without it, download a newer installer and open it again from Tools. It replaces only the files an earlier Canica installed and keeps any you edited.

## Return to the previous menu

Select your previous theme, disable **CANICA** in **System Settings → Services** and reboot. The installed files and your library stay on the card. The installer log is `share/system/logs/canica-instalacion.txt`. If you built and installed through the separate **ES_PATCHED** service, use the rollback script in the [build guide](../tools/canica/README.md#install-or-remove-a-manual-build).
