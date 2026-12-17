/* Native-resolution object primitive. Original bottom-up 160x100 coordinates,
 * clipped into the same centre-anchored projection as the ground. */
/* One render-thread scratch area; no per-frame allocation or large stack. */
static u32 rtg_object_offsets[1920];
static s32 rtg_ceildiv(s32 a,s32 b) {return a>=0?(a+b-1)/b:a/b;}
void rtg_scene_object(const struct rtg_layout *p,u8 *out,const s32 *v,
 const u8 *flags,const u8 *src,const u8 *lut,u32 step) {
 s32 left,right,top,bottom,x0,x1,y0,y1,x,y,dw,dh,cx0,cx1,cy0,cy1;
 u32 sw=(u32)v[16],sh=(u32)v[17],horizontal,vertical,inc,first;
 if(v[12]<=0 || v[13]<=0 || v[12]>1024 || v[13]>1024 || !sw || !sh || sw>1024 || sh>1024)return;
 if(step!=2)step=1;
 left=(s32)p->width/2+rtg_ceildiv((v[6]+v[8]-80)*(s32)p->height,120);
 right=(s32)p->width/2+rtg_ceildiv((v[6]+v[8]+v[12]-80)*(s32)p->height,120);
 top=(s32)p->height-rtg_ceildiv((v[7]+v[9]+v[13])*(s32)p->height,100);
 bottom=(s32)p->height-rtg_ceildiv((v[7]+v[9])*(s32)p->height,100);
 dw=right-left;dh=bottom-top;if(dw<=0 || dh<=0)return;
 cx0=(s32)p->width/2+rtg_ceildiv((v[2]-80)*(s32)p->height,120);
 cx1=(s32)p->width/2+rtg_ceildiv((v[2]+v[4]-80)*(s32)p->height,120);
 /* Original full-width clip is a viewport, not a 4:3 artwork boundary. */
 if(v[2]==0 && v[4]==160){cx0=0;cx1=(s32)p->width;}
 cy0=(s32)p->height-rtg_ceildiv((v[3]+v[5])*(s32)p->height,100);
 cy1=(s32)p->height-rtg_ceildiv(v[3]*(s32)p->height,100);
 x0=left>cx0?left:cx0;if(x0<0)x0=0;
 y0=top>cy0?top:cy0;if(y0<0)y0=0;
 x1=right<cx1?right:cx1;if(x1>(s32)p->width)x1=(s32)p->width;
 y1=bottom<cy1?bottom:cy1;if(y1>(s32)p->height)y1=(s32)p->height;
 if(x0>=x1 || y0>=y1)return;
 horizontal=flags[1]?sh:sw;vertical=flags[1]?sw:sh;
 inc=(horizontal<<16)/(u32)dw;
 first=(u32)rtg_muldiv(x0-left,(s32)(horizontal<<16),dw);
 /* All supported modes hoist source orientation/clamping out of the pixel loop.
  * Exact quotient/remainder stepping replaces the per-row wide division. */
 if(p->width<=1920) {
  u32 *offsets=rtg_object_offsets,n=0,k,across=first;
  u32 numerator=(u32)(bottom-1-y0)*vertical;
  u32 up=numerator/(u32)dh,rem=numerator%(u32)dh;
  u32 delta=vertical*step,whole=delta/(u32)dh,part=delta%(u32)dh;
  for(x=x0;x<x1;x+=(s32)step) {
   u32 sample=across>>16;
   if(sample>=horizontal)sample=horizontal-1;
   if(flags[1]?flags[3]:flags[2])sample=horizontal-1-sample;
   offsets[n++]=flags[1]?sample*sw:sample;
   across+=inc*step;
  }
  for(y=y0;y<y1;y+=(s32)step) {
   u32 sample=up;
   u8 *dst=out+y*p->pitch;
   const u8 *row;
   if(sample>=vertical)sample=vertical-1;
   if(flags[1]?flags[2]:flags[3])sample=vertical-1-sample;
   row=src+(flags[1]?sample:sample*sw);
   if(step==1) {
    for(k=0;k<n;k++) {
     u8 value=row[offsets[k]];
     if(!flags[0] || value!=((u32)v[18]&255))dst[x0+(s32)k]=lut[value];
    }
   } else {
    for(k=0,x=x0;k<n;k++,x+=2) {
     u8 value=row[offsets[k]];
     if(flags[0] && value==((u32)v[18]&255))continue;
     value=lut[value];dst[x]=value;
     if(x+1<x1)dst[x+1]=value;
     if(y+1<y1){dst[p->pitch+x]=value;if(x+1<x1)dst[p->pitch+x+1]=value;}
    }
   }
   if(y+(s32)step<y1) {
    up-=whole;
    if(rem<part){up--;rem+=(u32)dh;}
    rem-=part;
   }
  }
  return;
 }
 for(y=y0;y<y1;y+=(s32)step) {
  u32 across=first,up=(u32)rtg_muldiv(bottom-1-y,(s32)(vertical<<16),dh)>>16;
  u8 *dst=out+y*p->pitch;
  for(x=x0;x<x1;x+=(s32)step) {
   u32 ix=flags[1]?up:across>>16,iy=flags[1]?across>>16:up;
   u8 value;
   if(ix>=sw)ix=sw-1;
   if(iy>=sh)iy=sh-1;
   if(flags[2])ix=sw-1-ix;
   if(flags[3])iy=sh-1-iy;
   value=src[iy*sw+ix];across+=inc*step;
   if(flags[0] && value==((u32)v[18]&255))continue;
   value=lut[value];dst[x]=value;
   if(step==2) {
    if(x+1<x1)dst[x+1]=value;
    if(y+1<y1){dst[p->pitch+x]=value;if(x+1<x1)dst[p->pitch+x+1]=value;}
   }
  }
 }
}
