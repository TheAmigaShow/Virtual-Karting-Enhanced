/* Guarantee truly black artwork borders on an indexed RTG screen. Prefer an
 * existing black pen, then an unused pen. Only a fully occupied non-black
 * palette requires remapping one pen to its nearest remaining colour. */
u32 rtg_art_palette(const u32 *original,u32 *prepared,const u8 *source) {
 u8 used[256];u32 i,j,pen=255,best=0,bestdist=0xffffffffu,flags=0;
 for(i=0;i<770;i++)prepared[i]=original[i];
 for(i=0;i<256;i++)if(!(original[1+i*3]|original[2+i*3]|original[3+i*3]))return i;
 for(i=0;i<256;i++)used[i]=0;
 for(i=0;i<64000;i++)used[source[i]]=1;
 for(i=256;i>0;i--)if(!used[i-1]){pen=i-1;break;}
 if(i==0) {
  for(j=0;j<255;j++) {
   u32 d=0,k;
   for(k=0;k<3;k++) {
    s32 delta=(s32)(original[1+255*3+k]>>24)-(s32)(original[1+j*3+k]>>24);
    d+=(u32)(delta*delta);
   }
   if(d<bestdist){bestdist=d;best=j;}
  }
  flags=0x10000u|(best<<8);
 }
 prepared[1+pen*3]=prepared[2+pen*3]=prepared[3+pen*3]=0;
 return flags|pen;
}
void rtg_art_prepare_palette(const struct rtg_layout *p,u8 *out,const u8 *src,
 const u32 *x,const u32 *y,u32 policy) {
 u32 row,col;u8 black=(u8)policy,replacement=(u8)(policy>>8);
 for(row=0;row<p->height;row++) {
  u8 *dst=out+row*p->pitch;
  if(row<p->art_y || row>=p->art_y+p->art_h) {
   for(col=0;col<p->pitch;col++)dst[col]=black;
  } else {
   for(col=0;col<p->art_x;col++)dst[col]=black;
   for(col=p->art_x+p->art_w;col<p->pitch;col++)dst[col]=black;
   for(col=0;col<p->art_w;col++) {
    u8 value=src[y[row-p->art_y]+x[col]];
    dst[p->art_x+col]=(policy&0x10000u) && value==255?replacement:value;
   }
  }
 }
}
