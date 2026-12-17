/* Host-only FS-UAE 3.1.66 / SDL2 compatibility workaround.
 * This emulator build sometimes requests a display mode before initializing
 * SDL video. Initialize the actual video subsystem, then call the real API.
 * Does not fabricate a display mode or change the Amiga emulation.
 * cc -shared -fPIC -o build/sdl_video_init_workaround.so tools/sdl_video_init_workaround.c -ldl
 */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdio.h>
int SDL_GetCurrentDisplayMode(int index, void *mode) {
    int (*get_mode)(int, void *) = dlsym(RTLD_NEXT, "SDL_GetCurrentDisplayMode");
    unsigned (*was_init)(unsigned) = dlsym(RTLD_NEXT, "SDL_WasInit");
    int (*init)(unsigned) = dlsym(RTLD_NEXT, "SDL_InitSubSystem");
    if (!was_init(32)) {
        int result = init(32);
        fprintf(stderr, "FS-UAE host SDL video initialization: %d\n", result);
        if (result != 0) return result;
    }
    return get_mode(index, mode);
}
