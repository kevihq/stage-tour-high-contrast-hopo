# STAGE TOUR High-Contrast HO/POs

An unofficial visual accessibility patch for STAGE TOUR. It gives hammer-ons and pull-offs a broad, low white center, so they're easier to distinguish from strum notes at a glance. The cue works across all five lanes, including Stage Power and power phrases.

## In game

| Regular play | Stage Power |
| --- | --- |
| ![Blue and yellow HO/POs with broad white centers alongside a yellow strum note with a smaller silver cap](media/HOPO-regular-play.png) | ![Orange notes during Stage Power, with broad white HO/PO centers and smaller silver strum caps](media/HOPO-stage-power.png) |

![A short gameplay loop showing HO/POs during regular play and Stage Power](media/HOPO-gameplay.gif)

## Requirements

- STAGE TOUR on Windows Steam, build **27266962**. The patch checks both game asset files before replacing either one.
- Python 3.11 or newer. The patch uses the standard library and works offline.
- About 1.4 GB of free space while installing, including a local backup of the two original game files.

## Install

1. Open the folder containing `patch.py`. If you have a ZIP, extract it first. If needed, install [Python](https://www.python.org/downloads/windows/) and make it available on your PATH.
2. In Steam, right-click STAGE TOUR and select **Manage → Browse local files**. Copy the path to the folder that contains `StageTour.exe`.
3. Close STAGE TOUR and let any Steam update finish. Open a terminal in the mod folder and run the command below with your actual game folder.

```powershell
python patch.py install "C:\Program Files (x86)\Steam\steamapps\common\STAGE TOUR"
```

4. Launch the game as usual. Try the Lead or Groove HO/PO tutorial or a familiar song in solo Practice.

## Backup and restore

The installer verifies and saves the two original files, `sharedassets1.assets` and `sharedassets1.assets.resS`, in `StageTour_Data/.high-contrast-hopo-backup/` inside your game folder before applying the patch. It prints the backup path when installation finishes. Running `install` again also checks that both backups are still usable.

Close the game and run the following command using the same folder. If an install or restore fails while replacing files, the patcher attempts to undo any replacements it already made. If the process was interrupted or a rollback failed, close the game, let Steam finish updating, then repeat the same command. If Steam updates to a new build, leave those files in place until the patch supports them.

```powershell
python patch.py restore "C:\Program Files (x86)\Steam\steamapps\common\STAGE TOUR"
```

## Install with an AI assistant

If your assistant can run commands on your computer, open this mod folder in its workspace and paste the following prompt.

```text
Help me install STAGE TOUR High-Contrast HO/POs on my Windows Steam copy.
Read the local README.md and use the supplied patch.py. Find the folder
containing StageTour.exe or ask me for its path. Wait for me to close the game
if it's running, and let any Steam update finish. From the mod folder, run
python patch.py install "<actual game folder>".

If the script reports an unsupported build, stop and tell me. On success,
give me the backup folder and the exact restore command for my game path.
Keep the files and this work local.
```

The patch changes the appearance of six HO/PO meshes using the assets in your own game installation.

This project will be withdrawn if RedOctane Games requests it or STAGE TOUR adds comparable HO/PO visibility in the game.
