/* Resolution-independent perspective background. Included by rtg_layout.c.
 * All wrapping arithmetic explicitly unsigned, matching the original 68030.
 * Per-pixel loops use adds, masks and table reads; divisions are per scanline.
 */
#ifdef __m68k__
extern s32 rtg_muldiv(s32 a,s32 b,s32 denominator);
#else
static s32 rtg_muldiv(s32 a,s32 b,s32 denominator) {
 return (s32)(((long long)a*b)/denominator);
}
#endif
#include "rtg_sky_curve.h"
#if defined(__m68k__) && !defined(RTG_DISABLE_FAST320)
extern void rtg_ground320(u8*,const u8*,const u8*,u32,u32,u32,u32,u32);
extern void rtg_sky320(u8*,const u8*,const s32*,u32,const u8*,u32);
extern void rtg_ground_span(u8*,const u8*,const u8*,u32,u32,u32,u32,u32,u32,u32);
extern void rtg_ground_cached(u8*,const u8*,const u8*,u32,u32,u32,u32,u32,u32,u32);
extern void rtg_sky_span(u8*,const u8*,const s32*,u32,const u8*,u32,u32,u32);
extern void rtg_flat320(u8*,u32,u32);
#endif
/* Runtime bridge supplies the session-owned translated texture. Fixtures leave
 * this null unless explicitly exercising cache equivalence. */
const u8 *rtg_native_texture;
static s32 rtg_scale_step(s32 value,s32 height) {
 if(height==240)return value/2;
 if(height==256)return (s32)(((long long)value*15)/32);
 return rtg_muldiv(value,120,height);
}
/* Precompute bent-sky offsets. Original 160-column curve in the central view;
 * angular continuation outside it. Panorama wraps at 512, never at 640-byte
 * storage stride (the last 128 bytes are the original wrap margin). */
void rtg_sky_map(const struct rtg_layout *p,s32 *map) {
 u32 x;
 for(x=0;x<p->width;x++) {
  s32 numerator=((s32)x-(s32)p->width/2)*240;
  s32 legacy=160+numerator/(s32)p->height;
  if(legacy>=0 && legacy<320)map[x]=rtg_sky_original[legacy/2];
  else {
   u32 magnitude=(u32)(numerator<0?-numerator:numerator);
   u32 t=magnitude*512/(160*p->height);
   if(t>4096)t=4096;
   map[x]=numerator<0?-(s32)rtg_sky_extension[t]:126+rtg_sky_extension[t];
  }
 }
}
/* camera: horizon,x,y,height numerator,heading. sky_mode 1=flat,2=panorama.
 * sky_rows bounds the supplied panorama allocation. All source bytes are
 * palette indices, translated through lut. step 2 samples quarter as many
 * scene pixels and repeats them into solid blocks, including odd edges. */
void rtg_scene_background(const struct rtg_layout *p,u8 *out,
 const s32 *camera,const s32 *trig,const u8 *texture,const u8 *lut,
 const u8 *sky,u32 sky_rows,const s32 *skymap,u32 sky_mode,u32 step) {
 u32 y,x,heading=(u32)camera[4]&1023;
 s32 h=camera[0],height=(s32)p->height;
 if(step!=2)step=1;
 for(y=0;y<p->height;y+=step) {
  u8 *dst=out+y*p->pitch;
  s32 denom=(101-2*h)*height-200*(s32)y;
  u32 ax=0,ay=0,sx=0,sy=0;
  s32 skyrow=119+h-(199-(s32)(y*200/p->height))/2;
  if(denom<0) {
   s32 q=rtg_muldiv(camera[3],2*height,denom);
   s32 ys=(s32)((u32)trig[heading]*(u32)q)>>11;
   s32 xs=(s32)((u32)trig[1024+heading]*(u32)q)>>4;
   u32 xb=0u-(u32)((s32)((u32)trig[2048+heading]*(u32)q-(u32)camera[1]-0x10000000u)>>4);
   u32 yb=(u32)((s32)((u32)trig[3072+heading]*(u32)q-(u32)camera[2]+0x20100000u)>>11);
   /* Anchor at the centre before walking left: changing only width must
    * produce an exact central crop, even when increments are rounded. */
   sx=(u32)rtg_scale_step(xs,height);
   sy=(u32)rtg_scale_step(ys,height);
   ax=xb-(u32)xs*81u+(p->width/2)*sx;
   ay=yb-(u32)ys*81u+(p->width/2)*sy;
   sx*=step;sy*=step;
  }
#if defined(__m68k__) && !defined(RTG_DISABLE_FAST320)
  if(step==1 || (!(p->width&1) && y+1<p->height)) {
   if(denom<0) {
    if(rtg_native_texture)rtg_ground_cached(dst,rtg_native_texture,lut,ax,ay,sx,sy,step,p->width,p->pitch);
    else rtg_ground_span(dst,texture,lut,ax,ay,sx,sy,step,p->width,p->pitch);
   }
   else if(sky_mode==2 && sky && sky_rows) {
    s32 row=skyrow;if(row<0)row=0;if((u32)row>=sky_rows)row=(s32)sky_rows-1;
    rtg_sky_span(dst,sky+(u32)row*640,skymap,(heading+1)/2,lut,step,p->width,p->pitch);
   } else {
    s32 band=skyrow-20;u8 c=lut[band<49?6:(band==49?7:14)];
    if(p->width==320 && p->pitch==320)rtg_flat320(dst,c,step);
    else {for(x=0;x<p->width;x++)dst[x]=c;
     if(step==2)for(x=0;x<p->width;x++)dst[p->pitch+x]=c;}
   }
   continue;
  }
#endif
  for(x=0;x<p->width;x+=step) {
   u8 value;
   if(denom<0) {
    s32 ix=(s32)(ax>>16);if(ix&32768)ix-=65536;
    value=lut[texture[((ay&0x7fe00u)+(u32)ix)&0x7ffffu]];
    ax-=sx;ay-=sy;
   } else if(sky_mode==2 && sky && sky_rows) {
    s32 row=skyrow;if(row<0)row=0;if((u32)row>=sky_rows)row=(s32)sky_rows-1;
    value=lut[sky[(u32)row*640+(((heading+1)/2+(u32)skymap[x])&511)]];
   } else {
    s32 band=skyrow-20;value=lut[band<49?6:(band==49?7:14)];
   }
   dst[x]=value;
   if(step==2) {
    if(x+1<p->width)dst[x+1]=value;
    if(y+1<p->height) {
     dst[p->pitch+x]=value;
     if(x+1<p->width)dst[p->pitch+x+1]=value;
    }
   }
  }
 }
}
