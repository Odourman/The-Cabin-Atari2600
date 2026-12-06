#!/usr/bin/env python3
"""Adapt legacy observer solely for newly allocated H4 code and exact controller receipts.
All changes are to emulator observer/test input, not ROM. Keep scratch guard.
"""
from pathlib import Path
import sys
root=Path(sys.argv[1])/"src/emucore"
def change(p,a,b):
    f=root/p;s=f.read_text();assert s.count(a)==1,(p,a,s.count(a));f.write_text(s.replace(a,b,1))
change("System.cxx","    if(hole) {",'''    const bool h5Allocated=std::getenv("QUAL_H5") && ((rrBank==1 && phys>=0x143c && phys<=0x14f3 && rrPc>=0xf43c && rrPc<=0xf4f3) || (rrBank==2 && rrPc>=0xf023 && rrPc<0xf331 && ((phys>=0x1023 && phys<0x13d1)||(phys>=0x1400 && phys<0x1600)||(phys>=0x1800 && phys<0x1896)||(phys>=0x1900 && phys<0x1996))));
    const bool h5RtsDummy=std::getenv("QUAL_H5") && rrBank==2 && rrPc==0xffbb && phys==0x122f && myCycles==rrBegin+6;
    if(h5RtsDummy) std::fprintf(stderr,"H5_RTS_DUMMY,%llu,%04x,%04x\\n",(unsigned long long)myCycles,rrPc,phys);
    if(hole && !h5Allocated && !h5RtsDummy) {''')
change("M6502.cxx","          rrStack=std::min(rrStack,unsigned(SP));",'''          static unsigned qualPrevBank=99;
          if(bank!=qualPrevBank) {
            std::fprintf(stderr,"QUAL_BANK,%llu,%u,%u,%04x,%u\\n",rrBegin,qualPrevBank,bank,unsigned(PC),unsigned(SP));
            qualPrevBank=bank;
          }
          if((bank==1 && PC==0xf43c)||(bank==2 && PC==0xf023))
            std::fprintf(stderr,"QUAL_HRECT,%llu,%u,%u\\n",rrBegin,unsigned(SP),unsigned(X));
          rrStack=std::min(rrStack,unsigned(SP));''')
# An independent bounded test policy. At every end-of-frame snapshot choose ordinary
# active-low controller bits. Candidate uses exact recorded read-sequence, never its
# own choices. No artificial RAM writes outside the explicitly labelled DIAG lane.
code=r'''
static unsigned qualJoy=255,qualFire=1;
static bool qualMode(const char* x) {
  const char* m=std::getenv("QUAL_MODE");
  return m && std::string(m)==x;
}
static void qualUpdate(const uInt8* m, unsigned long long frame) {
  if(qualMode("diag")) { qualJoy=239;qualFire=1;return; }
  qualJoy=255;qualFire=1;
  if(m[0x41]) { qualFire=((frame/12)%2)?0:1;return; }
  if(m[0x5d]) return;
  int x=m[0x0c],y=m[0x0d],gx=48,gy=44;
  int nearest=-1,dist=1000;
  for(int k=0;k<2;k++) if(m[0x45+k]) {
    int dx=int(m[0x47+k])+5-x,dy=int(m[0x49+k])+2-y;
    int d=std::abs(dx)+std::abs(dy);
    if(d<dist) {dist=d;nearest=k;}
  }
  int dx=0,dy=0;
  if(nearest>=0) {
    int mx=int(m[0x47+nearest])+5,my=int(m[0x49+nearest])+2;
    int ax=mx-x,ay=my-y;
    // Attack toward a nearby monster, with periodic releases and retreat.
    if(qualMode("evade")) {
      dx=ax>0?-1:1; dy=ay>0?-1:1;
      if(x<8)dx=1;if(x>88)dx=-1;if(y<8)dy=1;if(y>80)dy=-1;
    } else if(std::abs(ax)<=18 && std::abs(ay)<=20 && !m[0x14]) {
      dx=ax>4?1:ax<-4?-1:0;dy=ay>5?1:ay<-5?-1:0;
      if(dx==0 && dy==0) dx=(ax>=0?1:-1);
      qualFire=0;
    } else if(std::abs(ax)<11 && std::abs(ay)<13) {
      if(std::abs(ax)>std::abs(ay)) dx=ax>=0?-1:1;
      else dy=ay>=0?-1:1;
    } else {
      if(!qualMode("expert")) {
        gx=mx+(ax>=0?-13:13);gy=my;
        if(std::abs(ax)<12) gy=my+(ay>=0?-17:17);
      }
      dx=gx>x+2?1:gx<x-2?-1:0;dy=gy>y+2?1:gy<y-2?-1:0;
    }
  } else {
    if(!qualMode("expert")) {
      if(m[0x4d]) {gx=0;gy=44;}
      else if(m[0x4e]) {gx=96;gy=44;}
      else {gx=(frame/150)%2?25:72;gy=(frame/250)%2?20:70;}
      if(frame%17<2 && !m[0x14]) qualFire=0;
    }
    dx=gx>x+2?1:gx<x-2?-1:0;dy=gy>y+2?1:gy<y-2?-1:0;
  }
  if(dx>0) qualJoy&=~128u;
  if(dx<0) qualJoy&=~64u;
  if(dy>0) qualJoy&=~32u;
  if(dy<0) qualJoy&=~16u;
}
'''
change("tia/TIA.cxx","static bool cabinInputsDone = false;",code+"\nstatic bool cabinInputsDone = false;")
change("tia/TIA.cxx",'  if (tag == 70 && std::getenv("RC1_HELD_FIRE")) live = 0;', '''  if (std::getenv("QUAL_MODE") && std::getenv("CABIN_INPUT_RECORD")) {
    if(tag==74) live=qualMode("diag")?239:qualJoy;
    else if(tag==70) live=qualMode("diag")?1:qualFire;
    else if(tag==83) live=qualMode("diag")?255:(qualMode("expert")||qualMode("evade"))?127:63;
  }
  if (tag == 70 && std::getenv("RC1_HELD_FIRE")) live = 0;''')
change("tia/TIA.cxx",'    std::fflush(stderr);\n    if (const char* path = std::getenv("CABIN_NATIVE_FRAMES"))','''    if(std::getenv("QUAL_MODE") && std::getenv("CABIN_INPUT_RECORD")) qualUpdate(mem,cabinFrameIndex);
    std::fflush(stderr);
    if (const char* path = std::getenv("CABIN_NATIVE_FRAMES"))''')

# Expert attempt 1 failed closed at PC F49A, X=$51, bus $F523. The
# instruction is BD D2 F5 (LDA $F5D2,X); page-cross dummy read is
# $F523, then effective $F623. Qualify only H4's two exact relocated sites,
# retain the original address/index/cycle/bank guards and log the full pair.
change("M6502.cxx","          if(bank==1 && PC==0xf20c) {",'''          if(std::getenv("QUAL_H4") && bank==1) {
            if(PC==0xf479 || PC==0xf49a) rrWatch=1;
            if(PC==0xf47c || PC==0xf49d) rrWatch=2;
          }
          if(bank==1 && PC==0xf20c) {''')
change("System.cxx","(rrPc!=0xf085&&rrPc!=0xf0ae)",'(rrPc!=0xf085&&rrPc!=0xf0ae&&!(std::getenv("QUAL_H4")&&(rrPc==0xf479||rrPc==0xf49a)))')
