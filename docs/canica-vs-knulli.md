# Canica and stock KNULLI

Canica 1.0.1 installs on the RG35XX H’s KNULLI Scarab image of May 11, 2026. KNULLI’s emulators, cores, BIOS files, settings menus and services stay as they are. Canica replaces the menu with a fork of KNULLI’s EmulationStation ([148 commits](https://github.com/eduarbo/batocera-emulationstation/compare/4041b56a714265de81de8165b34fbd10f313a891...578b422b0e48f381b3c3917cd4fef40b58180700) on the version Scarab ships) and its own theme. It adds a service, a battery guard, a save adapter around KNULLI’s game launcher and an update channel of its own. To go back, choose your previous theme, turn **CANICA** off in **System Settings → Services** and restart. After a KNULLI update to a later release, the console opens KNULLI’s menu until a Canica release supports it.

## Side by side

| | Stock KNULLI | Canica |
| --- | --- | --- |
| Home | The selected theme’s system list | Category tabs (L1/R1) with console cards that preview your recent games, play history and daily suggestions |
| Search | A text filter typed on the on-screen keyboard | Word completion and next-word suggestions picked with the gamepad |
| A on a game | Starts it as KNULLI’s Auto Save/Load setting says | Continues from the newest save state, unless a newer in-game save has arrived |
| X on a game | KNULLI’s save-state manager: slots with screenshot and date | The same saves as screenshot cards with readable dates (“Today · 18:17”), or “New game” |
| Back to a game | Last Played, save states on X and Quick Resume at power-on (when turned on) | Also FN + START from the menu, a switcher with your last fifteen games (FN + SELECT, also from inside a game that keeps an automatic save) and Extras → Continue |
| Opening a game | The game’s image while it starts | Its screenshot at its own pixel size, with a progress bar until the emulator draws |
| Brightness keys | No feedback in the menu | A brightness meter next to the volume one |
| Updates | KNULLI system updates | Also signed Canica updates: ask first, automatic or off |
| Language | KNULLI’s languages | Canica’s own screens in Spanish or English; KNULLI’s menus keep their translations |

## Bugs fixed

- **Settings survive a power cut.** KNULLI’s menu rewrites `knulli.conf`, `es_settings.cfg` and `gamelist.xml` in place, so a power loss or forced restart at the wrong moment can leave one empty. Canica writes a new copy and swaps it in, under the same lock `knulli-settings-set` uses.
- **A broken video no longer freezes the menu.** Stock waits on the interface thread, with no time limit, for VLC to read a video. Canica reads it in the background with a time limit, shows the still and stops trying a file VLC failed on until it changes.
- **A talkative emulator no longer ends its game.** Stock keeps the first 300 lines of a game’s output with `head`, which then closes the pipe, so a launcher or emulator that writes more can be stopped mid-game. Canica keeps the same 300 lines and lets the rest drain.
- **Waking from sleep closes the screen saver** instead of leaving it on screen.
- **Play time skips sleep.** A suspended game no longer adds hours.
- **The web API’s `/addgames` applies reset values**, such as removing a favorite or clearing a last-played date.

## Faster and lighter

- **Games start sooner.** The launcher starts while the menu releases the screen and sound, and KNULLI’s game configuration stays loaded between games. Game-start scripts run side by side, evmapy starts with the emulator, and a fixed half-second wait is gone.
- **The menu comes back sooner.** It returns as soon as the emulator exits, with a fade half as long, and restores its fonts in one pass instead of drawing every glyph again: under 0.01 seconds instead of 0.5–0.7 with Canica’s 29 fonts.
- **Less work while idle.** The home and game lists draw a frame only when something on screen changes, and videos and slideshows pause after a minute without input.
- **Videos load off the interface thread**, so the menu keeps responding while a video and its sound output open.
- **The main menu opens faster.** Stock runs `knulli-version` four times each time it opens, about a quarter of a second each; Canica reads the version once at start-up.
- **Shorter start-up.** MAME’s game names load in the background while the window and views are made, instead of afterwards.
- **Less memory for fonts.** Each fallback font is read once and shared, instead of once for every font that needs it (DroidSansFallbackFull alone is 4 MB).

## Also new

- **Activity** (START → Canica): total time, the last seven days, streaks, the most played games and your favorite hour and day.
- **Battery guard:** at the end of the charge, Canica closes the game the way KNULLI does and shuts down. A game with Auto Save on keeps its state, and with Quick Resume on, KNULLI reopens it at power-on. It warns once at 5%.
- **Console logos and pictures** (pictures for 32 systems), and two looks, Iris and Amber.
- **Canica’s logo at power-on.** KNULLI’s logo returns when Canica is turned off.
- **Last Played lists only games**, without tools, emulators or the screenshot viewer.
- **Safe fallback:** if Canica cannot start, the console opens KNULLI’s menu.

## Unchanged

KNULLI’s emulators, cores, BIOS files and services are untouched, and Canica changes no KNULLI setting other than turning its own service on. Games still start through KNULLI’s launcher, wrapped by Canica’s save adapter. On this Scarab release the RG35XX H does not join a router in WPA2/WPA3 transition mode; a [proposed fix](https://github.com/knulli-cfw/knulli-linux/pull/115) is not in a KNULLI release yet, and Canica does not change that. Canica runs only on the RG35XX H with this Scarab image.
