#if defined(__m68k__) && !defined(RTG_DISABLE_FAST320)
extern void rtg_affine_span(u8*,const u8*,const u8*,u32,u32,u32,s32,s32,u32,u32,u32,u32);
extern void rtg_affine_cached(u8*,const u8*,const u8*,u32,u32,u32,s32,s32,u32,u32,u32,u32);
#endif
/* Native flyover/overhead sampling. v[0..5] are original row origin,
 * column steps and row steps; v[9..12] are the legacy clip rectangle.
 * Keep independent row/column quantisation and original texture wrapping. */
void rtg_scene_affine(const struct rtg_layout *p,u8 *out,const s32 *v,
 const u8 *texture,const u8 *lut,u32 step) {
 s32 left,right,top,bottom,x,y,x0,y0;
 u32 dx,dy;
 s32 xinc=rtg_scale_step(v[2],(s32)p->height);
 s32 yinc=rtg_scale_step(v[3],(s32)p->height);
 if(step!=2)step=1;
 left=(s32)p->width/2+rtg_ceildiv((v[9]-80)*(s32)p->height,120);
 right=(s32)p->width/2+rtg_ceildiv((v[9]+v[11]-80)*(s32)p->height,120);
 if(v[9]==0 && v[11]==160){left=0;right=(s32)p->width;}
 top=rtg_ceildiv(v[10]*(s32)p->height,100);
 bottom=rtg_ceildiv((v[10]+v[12])*(s32)p->height,100);
 x0=left<0?0:left;y0=top<0?0:top;
 if(x0>(s32)p->width)x0=(s32)p->width;
 if(right<0)right=0;
 if(right>(s32)p->width)right=(s32)p->width;
 if(bottom>(s32)p->height)bottom=(s32)p->height;
 /* Clear borders only; the sampled rectangle is overwritten below. */
 for(y=0;y<(s32)p->height;y++) {
  if(y<y0 || y>=bottom || x0>=right || v[11]<=0 || v[12]<=0) {
   for(x=0;x<(s32)p->width;x++)out[y*p->pitch+x]=lut[0];
  } else {
   for(x=0;x<x0;x++)out[y*p->pitch+x]=lut[0];
   for(x=right;x<(s32)p->width;x++)out[y*p->pitch+x]=lut[0];
  }
 }
 if(v[11]<=0 || v[12]<=0)return;
 for(y=y0;y<bottom;y+=(s32)step) {
  s32 relrow=y*100-v[10]*(s32)p->height;
  u32 rx=(u32)v[0]+(u32)rtg_muldiv(v[4],relrow,(s32)p->height);
  u32 ry=(u32)v[1]+(u32)rtg_muldiv(v[5],relrow,(s32)p->height);
  u32 cx=(u32)v[2]*(u32)(81-v[9])+(u32)((s32)x0-(s32)p->width/2)*(u32)xinc;
  u32 cy=(u32)v[3]*(u32)(81-v[9])+(u32)((s32)x0-(s32)p->width/2)*(u32)yinc;
  s32 rowx=(s32)rx>>16;
#if defined(__m68k__) && !defined(RTG_DISABLE_FAST320)
  if(right>x0) {
   if(rtg_native_texture)rtg_affine_cached(out+y*p->pitch+x0,rtg_native_texture,lut,(u32)rowx+(ry&0x7fe00u),cx,cy,xinc,yinc,(u32)(right-x0),step,(u32)(y+1<bottom),p->pitch);
   else rtg_affine_span(out+y*p->pitch+x0,texture,lut,(u32)rowx+(ry&0x7fe00u),cx,cy,xinc,yinc,(u32)(right-x0),step,(u32)(y+1<bottom),p->pitch);
   continue;
  }
#endif
  for(x=x0;x<right;x+=(s32)step) {
   u32 index=((u32)rowx+(ry&0x7fe00u)+(u32)((s32)cx>>16)+(cy&0xfffffe00u))&0x7ffffu;
   u8 value=lut[texture[index]];
   for(dy=0;dy<step && y+(s32)dy<bottom;dy++)
    for(dx=0;dx<step && x+(s32)dx<right;dx++)out[(y+dy)*p->pitch+x+dx]=value;
   cx+=(u32)xinc*step;cy+=(u32)yinc*step;
  }
 }
}
