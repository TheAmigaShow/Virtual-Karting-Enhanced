/* Isolated scalar edge helper. The normal RTG C renderer stays unchanged.
 * Target calls only for odd-width/height 2x2 frames after background rendering;
 * regular spans already selected mips in assembly. Host oracle filters all rows.
 */
#ifndef MIP_HOST
 typedef unsigned int u32;typedef signed int s32;typedef unsigned char u8;
 struct rtg_layout {u32 width,height,pitch,bytes,art_x,art_y,art_w,art_h;s32 scene_x0,scene_dx,scene_dy;};
 extern s32 rtg_muldiv(s32,s32,s32);
#endif
extern const u8 *mip_texture;
void mip_edge_filter(const struct rtg_layout *p,u8 *out,const s32 *cam,
 const s32 *trig,const u8 *tex,const u8 *lut,const u8 *sky,u32 rows,
 const s32 *map,u32 sky_mode,u32 step) {
 u32 y,x,heading=(u32)cam[4]&1023; s32 height=(s32)p->height;
 (void)tex;(void)lut;(void)sky;(void)rows;(void)map;(void)sky_mode;
 for(y=0;y<p->height;y+=step) {
  s32 den=(101-2*cam[0])*height-200*(s32)y,q,ys,xs;
  u32 sx,sy,ax,ay,mx,my,footprint,level;
#ifndef MIP_HOST
  if(!(p->width&1) && y+1<p->height)continue;
#endif
  if(den>=0)continue;
  q=rtg_muldiv(cam[3],2*height,den);
  ys=(s32)((u32)trig[heading]*(u32)q)>>11;
  xs=(s32)((u32)trig[1024+heading]*(u32)q)>>4;
  sx=(u32)rtg_muldiv(xs,120,height);sy=(u32)rtg_muldiv(ys,120,height);
  ax=0u-(u32)((s32)((u32)trig[2048+heading]*(u32)q-(u32)cam[1]-0x10000000u)>>4)-(u32)xs*81u+(p->width/2)*sx;
  ay=(u32)((s32)((u32)trig[3072+heading]*(u32)q-(u32)cam[2]+0x20100000u)>>11)-(u32)ys*81u+(p->width/2)*sy;
  sx*=step;sy*=step;
  mx=(s32)sx<0?0u-sx:sx;my=((s32)sy<0?0u-sy:sy)*128u;footprint=mx>my?mx:my;
  if(footprint<0x10000u)continue;level=footprint>=0x20000u?2:1;
  for(x=0;x<p->width;x+=step) {
   s32 ix=(s32)(ax>>16);u32 index;u8 v;
   if(ix&32768)ix-=65536;
   index=((ay&0x7fe00u)+(u32)ix)&0x7ffffu;
   v=level==2?mip_texture[131072+((index>>4)&0x7f80u)+((index>>2)&127u)]:mip_texture[((index>>2)&0x1ff00u)+((index>>1)&255u)];
   out[y*p->pitch+x]=v;
   if(step==2) {
    if(x+1<p->width)out[y*p->pitch+x+1]=v;
    if(y+1<p->height) {
     out[(y+1)*p->pitch+x]=v;
     if(x+1<p->width)out[(y+1)*p->pitch+x+1]=v;
    }
   }
   ax-=sx;ay-=sy;
  }
 }
}
