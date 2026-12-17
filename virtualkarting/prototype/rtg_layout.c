/* Resolution contract for the RTG renderer. No OS dependencies. */
typedef unsigned int u32;
typedef signed int s32;
typedef unsigned char u8;
struct rtg_layout {
 u32 width,height,pitch,bytes;
 u32 art_x,art_y,art_w,art_h;
 s32 scene_x0,scene_dx,scene_dy;
};
/* Art is 320x200 with the original intended 4:3 display aspect. Reject modes
 * that would shrink it. Scene coordinates use signed 16.16 legacy pixels. */
int rtg_layout_make(struct rtg_layout *p,u32 w,u32 h) {
 u32 aw,ah;
 if(!p || w<320 || (h<240 && !(w==320 && h==200)) || w>1920 || h>1200)return 0;
 if(w*3>=h*4){ah=h;aw=h*4/3;}else{aw=w;ah=w*3/4;}
 if(w==320 && h==200){aw=320;ah=200;}
 if(aw<320 || ah<200)return 0;
 p->width=w;p->height=h;p->pitch=(w+15)&~15u;p->bytes=p->pitch*h;
 p->art_w=aw;p->art_h=ah;p->art_x=(w-aw)/2;p->art_y=(h-ah)/2;
 p->scene_dx=(240u<<16)/h;
 p->scene_dy=(200u<<16)/h;
 p->scene_x0=(160<<16)-(s32)((w/2)*p->scene_dx);
 return 1;
}
/* Precalculate all bitmap mappings at startup, rather than divide during
 * presentation. Caller owns x[art_w], y[art_h], and boundary tables. */
void rtg_layout_maps(const struct rtg_layout *p,u32 *x,u32 *y,u32 *xb,u32 *yb) {
 u32 n;
 for(n=0;n<p->art_w;n++)x[n]=n*320/p->art_w;
 for(n=0;n<p->art_h;n++)y[n]=(n*200/p->art_h)*320;
 for(n=0;n<=320;n++)xb[n]=(n*p->art_w+319)/320;
 for(n=0;n<=200;n++)yb[n]=(n*p->art_h+199)/200;
}
/* Startup asset preparation. Pre-scaled images can subsequently be copied
 * without resampling; black is the current palette's black pen, not assumed 0. */
void rtg_art_prepare(const struct rtg_layout *p,u8 *out,const u8 *src,
                     const u32 *x,const u32 *y,u8 black) {
 u32 row,col;
 for(row=0;row<p->height;row++)for(col=0;col<p->pitch;col++)out[row*p->pitch+col]=black;
 for(row=0;row<p->art_h;row++)for(col=0;col<p->art_w;col++)
  out[(row+p->art_y)*p->pitch+col+p->art_x]=src[y[row]+x[col]];
}
/* Preserve the vertical camera framing. Wider displays change horizontal
 * coverage only; horizon values remain in original 200-row coordinates. */
s32 rtg_horizon_y(const struct rtg_layout *p,s32 original_y) {
 return original_y*(s32)p->height/200;
}

#include "rtg_player.c"
#include "rtg_scene.c"
#include "rtg_object.c"
#include "rtg_affine.c"
#include "rtg_hud.c"
#include "rtg_art_palette.c"
