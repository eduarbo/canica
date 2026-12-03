# Canica for the Anbernic RG35XX H

Browse by console, watch a game inside its card, and pick up from a save you recognize. Real footage from my RG35XX H.

<p><a href="docs/media/canica/iris/metal-slug.gif"><img src="docs/media/canica/previews/iris/metal-slug.gif" width="49%" loading="lazy" alt="Metal Slug · Neo Geo in Iris"></a> <a href="docs/media/canica/ambar/metal-slug.gif"><img src="docs/media/canica/previews/ambar/metal-slug.gif" width="49%" loading="lazy" alt="Metal Slug · Neo Geo in Amber"></a></p>

The selected card plays the Neo Geo run-and-gun in the library.

[Install Canica 1.0.1](docs/canica-rg35xx-h.md) · [Watch all the demos](docs/canica-en-accion.md) · [Compare with stock KNULLI](docs/canica-vs-knulli.md) · [Bring your own ROMs](docs/canica-rg35xx-h.md#bring-your-own-roms) · [My RomM and TV setup](docs/canica-rg35xx-h.md#from-the-handheld-to-a-tv-with-romm)

## From Game Boy Advance to the arcade

<p><a href="docs/media/canica/iris/iris-ambar.gif"><img src="docs/media/canica/previews/iris/iris-ambar.gif" width="49%" loading="lazy" alt="Advance Wars on Game Boy Advance in Iris"></a> <a href="docs/media/canica/ambar/iris-ambar.gif"><img src="docs/media/canica/previews/ambar/iris-ambar.gif" width="49%" loading="lazy" alt="Advance Wars on Game Boy Advance in Amber"></a></p>

The Game Boy Advance shelf in action with *Advance Wars*. **L1 / R1** switch consoles in the game list.

<p><a href="docs/media/canica/iris/arcade-tate.gif"><img src="docs/media/canica/previews/iris/arcade-tate.gif" width="49%" loading="lazy" alt="Battle Garegga in portrait in Iris"></a> <a href="docs/media/canica/ambar/arcade-tate.gif"><img src="docs/media/canica/previews/ambar/arcade-tate.gif" width="49%" loading="lazy" alt="Battle Garegga in portrait in Amber"></a></p>

*Battle Garegga* plays upright inside its portrait card.

## Find a game. Pick a save.

<p><a href="docs/media/canica/iris/buscar.gif"><img src="docs/media/canica/previews/iris/buscar.gif" width="49%" loading="lazy" alt="Search the library in Iris"></a> <a href="docs/media/canica/ambar/buscar.gif"><img src="docs/media/canica/previews/ambar/buscar.gif" width="49%" loading="lazy" alt="Search the library in Amber"></a></p>

Press **Y** to search using the D-pad. The keyboard suggests words as you type.

<p><a href="docs/media/canica/iris/elegir-ranura.gif"><img src="docs/media/canica/previews/iris/elegir-ranura.gif" width="49%" loading="lazy" alt="Super Metroid Redux · compare saved scenes in Iris"></a> <a href="docs/media/canica/ambar/elegir-ranura.gif"><img src="docs/media/canica/previews/ambar/elegir-ranura.gif" width="49%" loading="lazy" alt="Super Metroid Redux · compare saved scenes in Amber"></a></p>

Move between slots 0 and 1. The screenshot, slot number and save time distinguish the two saves made one minute apart.

## Rediscover a favorite

<p><a href="docs/media/canica/iris/chef.gif"><img src="docs/media/canica/previews/iris/chef.gif" width="49%" loading="lazy" alt="Chef’s Picks in Iris"></a> <a href="docs/media/canica/ambar/chef.gif"><img src="docs/media/canica/previews/ambar/chef.gif" width="49%" loading="lazy" alt="Chef’s Picks in Amber"></a></p>

Chef’s Picks draws from your favorites across systems, in a new order every time.

<p><a href="docs/media/canica/iris/visor.gif"><img src="docs/media/canica/previews/iris/visor.gif" width="49%" loading="lazy" alt="Open the media viewer in Iris"></a> <a href="docs/media/canica/ambar/visor.gif"><img src="docs/media/canica/previews/ambar/visor.gif" width="49%" loading="lazy" alt="Open the media viewer in Amber"></a></p>

Use the D-pad to browse full-screen media.

## From my handheld to my TVs

I sync my handheld library and saves with RomM. My custom TV launchers include a game browser backed by the same library, so I can pick a game on the couch and carry on from a compatible in-game save. Canica runs locally on the handheld. The RomM sync client and TV launchers are separate parts of my setup. [How the handoff works](docs/canica-rg35xx-h.md#from-the-handheld-to-a-tv-with-romm)

## What you need

Canica 1.0.1 runs on the **RG35XX H** with the May 11, 2026 KNULLI Scarab image. The kit adds my EmulationStation fork, the theme with its console logos and pictures, and a service that makes Canica the menu at every power-on, also after a reset or a drained battery; the installer adds the save adapter. Canica keeps itself up to date: it checks a signed channel on GitHub and asks before installing a new version (START → Canica, where updates can also be automatic or off). It also adds a game switcher (FN + SELECT, or Extras → Continuar), an activity page, and a guard that saves the game and shuts down when the battery runs out. It follows the console’s language: Spanish on a console set to Spanish, English on any other. Canica’s logo replaces KNULLI’s at power-on, and a game opens over its own capture with a progress bar. RomM is optional: every library control works with your own files. [Download the kit](https://github.com/eduarbo/canica/releases/latest). The theme and its artwork are licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), and the project’s own code under the MIT License; the kit includes both texts. The guide covers setup, controls and how to restore the original menu. [Install and verify](docs/canica-rg35xx-h.md) · [Build the frontend](tools/canica/README.md)

This repository holds the installer, the save adapter, the [theme’s source](source/LEEME.md) and the guides. The [firmware fork](https://github.com/eduarbo/knulli-linux) carries the H700 integration. The [frontend fork](https://github.com/eduarbo/batocera-emulationstation) implements the cards, navigation and search. The [build tools](https://github.com/eduarbo/knulli-console-bundles) provide the ARM64 build and recovery scripts. At `ff02e3d` the firmware had nine commits beyond Scarab, covering suspend, battery, DraStic, per-game settings and Wi-Fi. At integration revision `f6a4e9e`, the difference was 12 commits across 18 files. [Pinned firmware comparison](https://github.com/eduarbo/knulli-linux/compare/c1c7de479e56691c6665723046d9f25500e5ee74...f6a4e9ed39c6cc49c6f5eecbcf08c22a6020ff3a) · [Integration PR](https://github.com/eduarbo/knulli-linux/pull/1)

## License

The project’s own code is released under the [MIT License](LICENSE). The theme and its artwork are licensed under [CC BY-SA 4.0](LICENSE-CC-BY-SA-4.0.txt). The console logos and pictures inside the kit are not mine. The logos come from [Art Book Next](https://github.com/anthonycaccese/art-book-next-es) by Anthony Caccese, with Dan Patrick’s system logos. The console pictures come from Anthony Caccese’s [NSO Menu Interpreted](https://github.com/anthonycaccese/nso-menu-interpreted-es-de) and its artists, most of them cut from Szymon Kulak’s [NSO-style system icons](https://github.com/szymon-kulak/es-de-moderntheme-nsoicons) (MIT); `art/hardware/README.md` in the theme credits them. Both sets are under [CC BY-NC-SA 2.0](https://creativecommons.org/licenses/by-nc-sa/2.0/), so the kit as a whole is for non-commercial use. Roboto and D-DIN ship with their SIL Open Font License inside the kit. Game artwork and footage in the recordings belong to their owners and appear only to show the interface.
