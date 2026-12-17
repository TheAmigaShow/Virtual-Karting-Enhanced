#ifdef __m68k__
extern void rtg_masked_row(u8*,const u8*,const u8*,u32);
#endif
/* Included by rtg_layout.c: startup-only scaling of the 15 original player
 * poses. Store source indices, so transparent zero is distinct from a mapped
 * black pen and palette changes do not invalidate the prepared artwork. */
struct rtg_player_pose { u32 offset,width,height; };
struct rtg_player_atlas { u32 bytes; struct rtg_player_pose pose[15]; };

static int rtg_player_unscaled(const struct rtg_layout *p) {
 return p->width==320 && (p->height==200 || p->height==240 || p->height==256);
}
u32 rtg_player_layout(const struct rtg_layout *p,struct rtg_player_atlas *a) {
 u32 size,pose,offset=0;
 if(!p || !a || (p->height<240 && !rtg_player_unscaled(p)) || p->height>1200)return 0;
 for(size=0;size<3;size++)for(pose=0;pose<5;pose++) {
  struct rtg_player_pose *d=&a->pose[size*5+pose];
  d->width=rtg_player_unscaled(p)?192-size*64:((192-size*64)*p->height+239)/240;
  d->height=rtg_player_unscaled(p)?56u>>size:(((56u>>size)*p->height)+199)/200;
  d->offset=offset;offset+=d->width*d->height;
 }
 a->bytes=offset;return offset;
}
/* h5 is the original 0x94c0-byte sprite bank. Channel payloads contain
 * 16 bytes per row: two 64-bit planes. Two adjacent channels form 4 planes. */
void rtg_player_prepare(const struct rtg_player_atlas *a,u8 *out,const u8 *h5) {
 u32 size,pose,x,y,plane;
 for(size=0;size<3;size++) {
  u32 rows=56u>>size,channels=(3-size)*2,stride=rows*16;
  u32 bank=size==0?0:(size==1?0x6900:0x8c00);
  for(pose=0;pose<5;pose++) {
   const struct rtg_player_pose *d=&a->pose[size*5+pose];
   const u8 *src=h5+bank+pose*channels*stride;
   for(y=0;y<d->height;y++)for(x=0;x<d->width;x++) {
    u32 sy=y*rows/d->height,sx=x*(3-size)*64/d->width;
    u32 pair=sx/64,bit=7-(sx&7),byte=(sx&63)/8,value=0;
    for(plane=0;plane<4;plane++)
     value|=((src[(pair*2+plane/2)*stride+sy*16+(plane&1)*8+byte]>>bit)&1)<<plane;
    out[d->offset+y*d->width+x]=(u8)value;
   }
  }
 }
}
/* Runtime only copies cached pixels. Position follows the original sprite
 * controls; horizontal placement is relative to screen centre. No resampling.
 * Caller passes the first live pair's visibility/position and selected pose. */
void rtg_player_blit(const struct rtg_layout *p,u8 *out,
 const struct rtg_player_atlas *a,const u8 *pixels,const u8 *lut,
 u32 size,u32 pose,s32 legacy_x,s32 legacy_y,u32 visible) {
 s32 left,top,x0,y0,x1,y1,x,y;
 const struct rtg_player_pose *d;
 if(!visible || size>=3 || pose>=5)return;
 d=&a->pose[size*5+pose];
 if(rtg_player_unscaled(p)) {
  left=legacy_x;
  top=legacy_y+(s32)p->height-200; /* preserve distance from bottom */
 } else {
  left=(s32)p->width/2+(legacy_x-160)*(s32)p->height/240;
  top=legacy_y*(s32)p->height/200;
 }
 x0=left<0?-left:0;y0=top<0?-top:0;
 x1=(s32)d->width;y1=(s32)d->height;
 if(x1>(s32)p->width-left)x1=(s32)p->width-left;
 if(y1>(s32)p->height-top)y1=(s32)p->height-top;
 for(y=y0;y<y1;y++) {
  const u8 *src=pixels+d->offset+y*d->width;
  u8 *dst=out+(top+y)*p->pitch;
  #ifdef __m68k__
  if(rtg_player_unscaled(p) && x1>x0)rtg_masked_row(dst+left+x0,src+x0,lut,(u32)(x1-x0));
  else
#endif
  for(x=x0;x<x1;x++) {u8 index=src[x];if(index)dst[left+x]=lut[index];}
 }
}
