#define rtg_scene_background rtg_scene_background_original
#include "prototype/rtg_layout.c"
#undef rtg_scene_background
#define MIP_HOST 1
#include "prototype/mipmap_edges.c"
u8 mip_enabled=2; const u8 *mip_texture; u32 mip_native_allowed=1;
void rtg_scene_background(const struct rtg_layout*p,u8*out,const s32*cam,const s32*trig,const u8*tex,const u8*lut,const u8*sky,u32 rows,const s32*map,u32 mode,u32 step) {
 rtg_scene_background_original(p,out,cam,trig,tex,lut,sky,rows,map,mode,step);
 if(mip_enabled && mip_native_allowed)mip_edge_filter(p,out,cam,trig,tex,lut,sky,rows,map,mode,step);
}
