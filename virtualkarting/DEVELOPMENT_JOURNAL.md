# Virtual Karting · engineering milestones

This public summary links the technical reports from each stage. Test recordings, personal configurations and the private development archive stay outside the repository.

1. **Race integration.** The [session loop](analysis/NATIVE_SESSION_INTEGRATION.md) connects menus and races. The [flyover](analysis/FLYOVER_INTEGRATION.md) uses the replacement renderer. Separate reports cover [controls](analysis/CONTROLS_INTEGRATION.md), [audio](analysis/MUSIC_INTEGRATION.md) and [records](analysis/RECORDS_INTEGRATION.md).
2. **Display costs.** The [copy audit](analysis/SCREEN_COPY_AUDIT.md) and [AGA versus RTG timings](analysis/AGA_RTG_320_BENCHMARK.md) distinguish scene drawing, conversion and display costs.
3. **RTG.** [Direct writes](analysis/RTG_DIRECT_BENCHMARK.md) use driver locks and double buffering where available. The [object renderer](analysis/RTG_OBJECT_ALLRES_BENCHMARK.md) precomputes the source offsets used by each visible column.
4. **Filtering.** The [extra filter](analysis/FILTER_EXTRA_BENCHMARK.md) chooses the mip level from the projected sample footprint and also runs during the opening flyover.
5. **Memory reduction.** The [flyover backup](analysis/FLYOVER_BACKUP_REDUCTION.md) was reduced before the [current-track loader](analysis/TRACK_STREAM_MEMORY.md) saved another 2,442,824 bytes of resident allocation per build. This is the final VK1 checkpoint.
