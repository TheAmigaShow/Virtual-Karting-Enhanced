/* Host-tested presentation-buffer conversion; Amiga RTG screen adapter pending.
 * Input bytes index the recovered 256-entry palette, not RGB332.
 * Output is explicitly R,G,B,A byte order, independent of CPU endianness.
 */
#include <stddef.h>
#include <stdint.h>
int vk_rgba_rows(uint8_t *dst, size_t dst_size, size_t dst_pitch,
                 const uint8_t *src, size_t src_size, size_t src_pitch,
                 size_t width, size_t height, const uint8_t palette[768])
{
    size_t x, y;
    if (!dst || !src || !palette || !width || !height) return 0;
    if (width > SIZE_MAX/4 || dst_pitch < width*4 || src_pitch < width) return 0;
    if (height-1 > (SIZE_MAX-width*4)/dst_pitch ||
        height-1 > (SIZE_MAX-width)/src_pitch) return 0;
    if (dst_size < (height-1)*dst_pitch+width*4 ||
        src_size < (height-1)*src_pitch+width) return 0;
    for (y=0; y<height; ++y) {
        for (x=0; x<width; ++x) {
            const uint8_t *rgb=palette+3*src[y*src_pitch+x];
            uint8_t *pixel=dst+y*dst_pitch+x*4;
            pixel[0]=rgb[0]; pixel[1]=rgb[1]; pixel[2]=rgb[2]; pixel[3]=255;
        }
    }
    return 1;
}
