# Virtual Karting Enhanced · Final

The [final assembly and C sources](work/track-stream/prototype/) use a shared track file. Only the active circuit and its mipmaps need to be resident. The [loader](work/track-stream/track_loader.s) checks the directory and payload checksums before entering a race.

- [AGA entry](work/track-stream/prototype/vk_live_aga.s) and [display loop](work/track-stream/prototype/vk_display_integration.s)
- [RTG entry](work/track-stream/prototype/vk_live_rtg.s) and [double buffering](work/track-stream/prototype/rtg_direct.s)
- [Engineering manual](ENGINEERING_MANUAL.md) and [development summary](DEVELOPMENT_JOURNAL.md)
- [Build requirements](../BUILDING.md)

The [base prototype](prototype/) also supplies code to VK2. The two source trees represent distinct stages of the renderer. The final target uses the files under `work/track-stream/prototype/`.
