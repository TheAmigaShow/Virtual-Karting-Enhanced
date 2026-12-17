# Virtual Karting Enhanced

Source and engineering notes for two Amiga 68030+ projects. Both replace the original checkerboard race display with a choice of full **1×1** rendering or solid **2×2** pixels. The HUD and cockpit stay sharp in either mode.

**Source only.** The original games, extracted game code, graphics, tracks, music, runtime archives, saved states and ROMs are excluded. Building requires privately prepared inputs. See [Building locally](BUILDING.md) before cloning for a build.

| Project | AGA | RTG |
|---|---|---|
| [Virtual Karting](virtualkarting/README.md) · Final | 320×200, PAL/NTSC switch, direct 2×2 conversion | Variable resolution, direct indexed buffers on compatible Picasso96 and CyberGraphX drivers, buffered fallback |
| [Virtual Karting II](virtualkarting2/README.md) · Preview 08 | Direct 2×2 conversion, planar cockpit and HUD, paired sky rows | Indexed screen requester, widescreen rendering, Fast RAM surface and graphics.library presentation |

## Explore the implementation

- [VK1 engineering manual](virtualkarting/ENGINEERING_MANUAL.md) covers scene projection, display ownership and the move to loading one track at a time.
- [VK2 development journal](virtualkarting2/DEVELOPMENT_JOURNAL.md) follows the sequel from the original track format through trackside objects, audio, flyovers and both display backends.
- [AGA measurements](virtualkarting2/bench08/Results.md) separate the cost of 2×2 conversion from the cost of sampling the ground.
- [RTG measurements](virtualkarting2/bench07/Results.md) compare drawing time from 320×200 to 1920×1080. These are emulation measurements with specific test scenes.

## Controls

Use the arrow keys or a joystick on port 2. Press **1** or **2** for pixel size, **F8** or **G** for the ground filter, **Tab** for PAL/NTSC on AGA and **Esc** to quit. The two games have different menus, save formats and track selections.

## Credits and distribution

The original Virtual Karting titles and their content belong to their respective rights holders. The projects use Mikael Kalms’ [chunky-to-planar routines](https://github.com/Kalmalyzer/kalms-c2p) and Frank Wille’s [ptplayer](https://aminet.net/mus/play/ptplayer.lha). See the [dependency notes](BUILDING.md#dependencies) for the required versions and local layout.

Keep private build inputs and outputs outside this repository. Please submit source and documentation changes without game data or builds. No project-wide redistribution licence has been added.
