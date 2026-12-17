# AGA versus RTG at 320x200

Preserved VK-Intro-AGA vs RTG R6 compatibility mode,320x200. Same FS-UAE/AROS68030 config with uaegfx installed for both. AGA display DMA active. Two runs in opposite order,3 tracks,16 frames per case:384 frames/build. Frozen simulation; traces and decoded final pixels identical. Excludes audio,startup,VBlank waiting and buffer-switch timing. AGA display=C2P plus planar overlays for2x2; RTG display=WriteChunkyPixels. Not physical68030 or WinUAE FPS.

| View | Sampling | AGA render | AGA display | AGA combined | RTG render | RTG upload | RTG combined |
|---|---|---:|---:|---:|---:|---:|---:|
| cockpit | 1x1 | 4.64 ms | 5.54 ms | 10.18 ms | 4.50 ms | 9.42 ms | 13.91 ms |
| cockpit | 2x2 | 1.13 ms | 2.28 ms | 3.41 ms | 2.40 ms | 9.01 ms | 11.41 ms |
| overhead | 1x1 | 12.30 ms | 5.71 ms | 18.02 ms | 11.57 ms | 8.88 ms | 20.45 ms |
| overhead | 2x2 | 2.81 ms | 2.03 ms | 4.84 ms | 3.71 ms | 8.96 ms | 12.67 ms |
