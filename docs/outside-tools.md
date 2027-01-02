# Large outside tools

[Overview](../README.md)

Some outside skills and local sound generators bring gigabytes (GB) of sound banks, recordings, models or programs, up to about 13 GB each. [tools/setup.py](../tools/setup.py) installs them into a folder of your choice, also on another drive. This folder is called the storage place. The tools are not linked into the skill folders: the agent reads them when a task needs them.

The small [outside guides](../skills/game-factory/references/tools.md#outside-guides) (about 10 MB) use the same setup. Agents fetch these texts themselves with `python3 tools/setup.py get NAME` when a task needs them. The English [required edit pass](../skills/game-factory/references/story.md#edit-player-text) uses `humanizer` (under 10 MB). Locate it with `python3 tools/setup.py get humanizer` from the Gamefactory repository. See [installed outside tools](../skills/game-factory/references/tools.md#installed-outside-tools) for the larger tools.

## Commands

Run them from the root folder of the Gamefactory repository.

```bash
python3 tools/setup.py list                              # tools, sizes, what is installed
python3 tools/setup.py path /mnt/data/gamefactory        # choose the storage place (example)
python3 tools/setup.py install sfx-skill                 # shows size, target and free space
python3 tools/setup.py install sfx-skill --yes           # installs the smallest set
python3 tools/setup.py install sfx-skill --variant recordings --yes   # later: add field recordings
python3 tools/setup.py where sfx-skill                   # folder and variables to use it
```

Without `--yes`, `install` only shows what it would do and ends with exit code 3.

## How it behaves

- **Start small.** The default of each tool is its smallest useful set. Add more when a task needs it. `install sfx-skill --variant recordings` adds field recordings, `install music-skill --add orchestra` adds single sound banks or a group, and `--variant full` adds them all. What is already there is used again.
- Installing can take several minutes, longer for large sets, and can run in the background.
- **One tool elsewhere.** `path --tool NAME FOLDER` gives one tool its own place. The choice is kept in `~/.config/gamefactory/tools.json` (or the file that the variable `GAMEFACTORY_SETUP_CONFIG` names), never in this repository.
- **Choose a variant.** Preview the size and components with `install NAME --variant V`. Add `--yes` to install it. Use `list` for recorded sizes and `list --measure` to measure again.
- **Update.** `update NAME` moves to the version that [sources.json](../sources.json) now records. It keeps unchanged data and leaves the old version in use if it fails. If only settings of a tool changed, nothing is downloaded or built again. News from the outside projects are only reported by [check_sources.py](sources.md#look-for-news).
- **Move and remove.** `move NAME FOLDER` moves without downloading again. If it is interrupted, repeat it. `remove NAME` deletes only what the setup created.
- **The drive or folder has another path now** (for example a new drive letter): run `path --tool NAME FOLDER` with the new path, and the setup finds the installation again.
- **Python is gone.** The settings file also records the Python each tool uses. If it is gone, `install NAME --python PATH --yes` names another one. With another Python version, the Python packages are built again.
- The chosen place holds installed tools, downloads, caches and separate [working directories](../skills/game-factory/references/documentation.md#manage-temporary-files). The settings file stays in your home folder. Setup uses disposable native directories for Git and a private empty Python working directory. Some Windows mounts under WSL (Windows Subsystem for Linux) lack the necessary permissions.

## What you need

- Git, Python 3.9 or newer, and for most tools Python 3.10 or newer with pip (the Python package installer).
- `ace-step` also needs a C++ compiler and `make`.
- `moss-sound` needs Python 3.12 and about 11 GB of free memory.

Linux x86-64 is required for `ace-step` and `moss-sound`. For `music-skill` on macOS, install FluidSynth with a package manager first. On WSL choose a storage folder with Linux file permissions.

## Check a setup before using it

Run `python3 tools/setup.py list` to see the registered names and variants. Replace the example storage folder with one outside Git. Preview the install and check the space it needs. After installing, use `python3 tools/setup.py where NAME` to find the runtime and environment variables for that tool. Try one small job in the [working directory](../skills/game-factory/references/documentation.md#manage-temporary-files) before a batch.

To preview an update, run `python3 tools/setup.py update NAME`. Add `--yes` to apply it. After a move or a change of interpreter, run `python3 tools/setup.py where NAME` again.
