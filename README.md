# Two Worlds II – Expanded World

Muskets, flintlocks, dueling pistols and new skills from *Raven's Cry* in *Two Worlds II HD*
(with *Pirates of the Flying Fortress*).

> **Note:** the installer builds the whole mod: muskets, pistols and skills, the sailable Raven's Cry schooner with
> crew, cannons, lanterns and damage, enemy ships, pirate musketeers and the Shipwright vendor. Everything is still
> in development; see `docs/status.md`.

## You need

- Two Worlds II HD with Pirates of the Flying Fortress (Steam)
- Vendetta – Curse of Raven's Cry (Steam)

You must own and have installed both games. The mod contains no files from either game. The
installer builds the mod on your PC from your own game files.

## Install

1. Download `TW2-ExpandedWorld-Installer.exe` and run it.
2. It finds both games through Steam. If it doesn't, click **Browse...** and pick the folders yourself.
3. Click **Install**. This takes about a minute.
4. Start the game with **Play** or the desktop shortcut *Two Worlds II - Expanded World*.

**Update** rebuilds the mod with a newer installer. **Uninstall** removes every file the installer
wrote. Your original game files are never changed.

The installer warns you about other mods in `WDFiles` or `WDFiles\Mods`, because they can conflict.

## How it works

- `data/sources.json` lists every file taken from the games: its path inside the game archives and
  its SHA-256. A file that doesn't match is reported instead of producing a broken mod.
- `twx/recipes/` holds the steps that turn those files into the mod's files:
  - models
  - inventory icons
  - parameters
  - hero animation states
  - particles
  - the sound bank
- `data/exe_patch.bin` holds the mod's own code changes. They are applied to a copy of your
  `TwoWorlds2_DX10.exe`, which is checked by hash, and the copy is saved as `TwoWorlds2_ExpandedWorld.exe`.
- The archive key is read from your own game exe.

## Building the installer

GitHub Actions (`.github/workflows/build.yml`) builds the exe with PyInstaller on every push. Pushing
a tag `v*` also attaches the exe to a GitHub release.

Developer tools (not part of the installer):

- `tools/make_sources.py` writes `data/sources.json`.
- `tools/make_exe_patch.py` writes `data/exe_patch.bin`. `tools/exe_chain/make_release.py` makes the release exe it is made from (the approved test exe without the file log and test redirects).
- `tests/` holds the tests:
  - `selftest.py` needs no game files.
  - `make_fake_games.py` + `run_build.py` + `run_install.py` run the whole chain end to end.
- `docs/status.md` is the current overview: what is installed, what works, known problems and what comes next.
- `docs/rc-skip-oppskrift.md` is the recipe for turning a Raven's Cry ship into a sailable TW2 ship (scripts, order, pitfalls, ship-specific values).
