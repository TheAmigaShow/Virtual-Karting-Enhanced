#ifdef __m68k__
extern void rtg_hud_row(u8*,const u8*,const u8*);
#endif
/* Startup-prepared four-pixel HUD groups. Cache source indices, not palette
 * pens: transparent zero remains distinct from an opaque mapped black pen.
 * Every fractional scale phase is covered, including unusual screen heights.
 * Scaled paths reuse these groups. Fully visible small-mode rows use the
 * separate assembly decoder below, skipping empty source bytes. */
/* Small 320-wide modes retain original HUD pixel dimensions. */
static int rtg_hud_unscaled(const struct rtg_layout *p) {
 return p->width==320 && (p->height==200 || p->height==240 || p->height==256);
}
struct rtg_hud_cache {
 u32 gcd,phases,stride,bytes;
 u32 width[240],next[240];
 s32 ybounds[1537]; /* original coordinates -512 through +1024 */
};
u32 rtg_hud_layout(const struct rtg_layout *p,struct rtg_hud_cache *c) {
 u32 a,b,r,i,phase,hx,hy;
 if(!p || !c || p->height>1200)return 0;
 if(p->height<240 && !rtg_hud_unscaled(p))return 0;
 hx=rtg_hud_unscaled(p)?240:p->height;
 hy=rtg_hud_unscaled(p)?200:p->height;
 for(i=0;i<240;i++){c->width[i]=0;c->next[i]=0;}
 a=hx;b=240;while(b){r=a%b;a=b;b=r;}
 c->gcd=a;c->phases=240/a;c->stride=(4*hx+239)/240;
 c->bytes=c->phases*256*c->stride;
 for(i=0;i<c->phases;i++) {
  phase=i*a+a-1;
  c->width[i]=(phase+4*hx)/240;
  c->next[i]=((phase+4*hx)%240)/a;
 }
 for(i=0;i<1537;i++)c->ybounds[i]=rtg_ceildiv(((s32)i-512)*(s32)hy,200);
 return c->bytes;
}
void rtg_hud_prepare(const struct rtg_layout *p,const struct rtg_hud_cache *c,u8 *out) {
 u32 phase,pattern,src,x,hx=rtg_hud_unscaled(p)?240:p->height;
 for(phase=0;phase<c->phases;phase++)for(pattern=0;pattern<256;pattern++) {
  u8 *dst=out+(phase*256+pattern)*c->stride;
  u32 fraction=phase*c->gcd+c->gcd-1;
  for(x=0;x<c->stride;x++)dst[x]=0;
  for(src=0;src<4;src++) {
   u32 begin=(fraction+src*hx)/240,end=(fraction+(src+1)*hx)/240;
   u8 index=(u8)(((pattern>>(3-src))&1)|(((pattern>>(7-src))&1)<<1));
   for(x=begin;x<end;x++)dst[x]=index;
  }
 }
}
void rtg_hud_segment(const struct rtg_layout *p,u8 *out,
 const struct rtg_hud_cache *c,const u8 *prepared,const u8 *payload,
 const u8 *lut,s32 original_x,s32 original_y,u32 rows) {
 s32 relx,left,fraction,top,bottom,y,x,groupx,anchor;
 u32 firstphase,phase,row,group,j,hx=rtg_hud_unscaled(p)?240:p->height;
 if(rows>512 || original_y < -512 || original_y>512 || original_x < -512 || original_x>512)return;
#ifdef __m68k__
 if(rtg_hud_unscaled(p) && original_x>=0 && original_x<=256) {
  s32 first=original_y<0?-original_y:0;
  s32 end=(s32)rows;
  if(end>(s32)p->height-original_y)end=(s32)p->height-original_y;
  for(y=first;y<end;y++)rtg_hud_row(out+(original_y+y)*p->pitch+original_x,payload+y*16,lut);
  return;
 }
#endif
 /* Outer HUD groups follow screen edges; timer/start prompts stay centred. */
 if(original_x<96){relx=original_x;anchor=0;}
 else if(original_x>=224){relx=original_x-320;anchor=(s32)p->width;}
 else{relx=original_x-160;anchor=(s32)p->width/2;}
 left=rtg_ceildiv(relx*(s32)hx,240)+anchor;
 fraction=(relx*(s32)hx+239)%240;if(fraction<0)fraction+=240;
 firstphase=(u32)fraction/c->gcd;
 for(row=0;row<rows;row++) {
  const u8 *source=payload+row*16;
  top=c->ybounds[original_y+(s32)row+512];bottom=c->ybounds[original_y+(s32)row+513];
  if(top<0)top=0;
  if(bottom>(s32)p->height)bottom=(s32)p->height;
  if(top>=bottom)continue;
  phase=firstphase;groupx=left;
  for(group=0;group<16;group++) {
   u32 shift=(group&1)?0:4;
   u32 pattern=((source[group/2]>>shift)&15)|(((source[8+group/2]>>shift)&15)<<4);
   const u8 *pixels=prepared+(phase*256+pattern)*c->stride;
   if(pattern && groupx<(s32)p->width && groupx+(s32)c->width[phase]>0) {
    for(j=0;j<c->width[phase];j++)if(pixels[j]) {
     u8 value=lut[pixels[j]];x=groupx+(s32)j;
     if(x>=0 && x<(s32)p->width)for(y=top;y<bottom;y++)out[y*p->pitch+x]=value;
    }
   }
   groupx+=(s32)c->width[phase];phase=c->next[phase];
  }
 }
}
void rtg_hud_lists(const struct rtg_layout *p,u8 *out,
 const struct rtg_hud_cache *c,const u8 *prepared,
 const u8 *const *heads,const u8 *lut) {
 s32 channel;
 for(channel=7;channel>=0;channel--) {
  const u8 *src=heads[channel];u32 segment;
  if(!src)continue;
  for(segment=0;segment<64;segment++) {
   u32 pos=((u32)src[0]<<8)|src[1],ctl=((u32)src[8]<<8)|src[9];
   s32 y=(s32)((pos>>8)|((ctl&4)<<6));
   s32 end=(s32)((ctl>>8)|((ctl&2)<<7));
   s32 x=(s32)(((pos&255)<<1)|(ctl&1))-128;
   if((ctl&128) || end<=y || end-y>512)break;
   rtg_hud_segment(p,out,c,prepared,src+16,lut+channel*16,x,y-65,(u32)(end-y));
   src+=16+(end-y)*16;
  }
 }
}
