# Virtual Karting II Enhanced · Final

The sequel adds trackside objects, six circuits and two kart classes. [The bridge](native/bridge.s) connects simulation ticks to rendering. The [menu code](native/menus.s) selects races, qualifying, tracks and options.

| Path | Implementation | Measurements |
|---|---|---|
| AGA | [320×200 display loop](native/AGA.s), [2×2 conversion](aga_display.s), [planar HUD and cockpit](native/aga_overlay.s) | [Preview 08](bench08/Results.md) |
| RTG | [Mode requester](native/rtg_mode_request.s), [scene renderer](native/rtg_scene_bridge.s), [screen presentation](native/RTG.s) | [Preview 07](bench07/Results.md) |

The [50 Hz audio task](native/sfx_task.s) consumes the same per-tick sound queue on AGA and RTG. Both builds draw scenery and opponents from far to near. Both Picasso96 and CyberGraphX use indexed modes and graphics.library presentation. AROS tested the real requester. Separate physical driver tests remain outstanding.

The [development journal](DEVELOPMENT_JOURNAL.md) records the experiments and verification. [Build requirements](../BUILDING.md) describe the external files. The [bitplane comparison](aga_compare.py) uses two local builds to check both display sizes, six circuits, messages and results.

## Final title screen

The AGA and RTG builds share the chrome “Enhanced” lettering from VK1. The [title importer](title_badge.py) maps it onto the existing indexed palette at build time. The game draws the completed title as a single bitmap.
