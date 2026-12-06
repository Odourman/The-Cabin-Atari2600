#!/usr/bin/env python3
"""Read-only supplemental observer and external controller policy. Frozen ROMs untouched."""
from pathlib import Path
import sys
root=Path(sys.argv[1])/"src/emucore"
def edit(path,a,b):
 p=root/path;s=p.read_text();assert s.count(a)==1,(path,a,s.count(a));p.write_text(s.replace(a,b,1))
edit("System.cxx","bool rrTracing=false,rrActive=false;", "bool h5WaitPending=false; unsigned long long h5WaitCycle=0; bool rrTracing=false,rrActive=false;")
edit("M6502.cxx","extern bool rrTracing,rrActive;", "extern bool h5WaitPending; extern unsigned long long h5WaitCycle; extern bool rrTracing,rrActive;")
edit("M6502.cxx","          rrStack=std::min(rrStack,unsigned(SP));",r'''          if(std::getenv("QUAL_H5") && ((bank==3 && PC==0xf877) || (bank==2 && (PC==0xf023||PC==0xf037||PC==0xf12c||PC==0xf154||PC==0xf221||PC==0xf23d||PC==0xf289||PC==0xf309||PC==0xf31d||PC==0xf139||PC==0xf151||PC==0xf1ee)) || (bank==1 && PC==0xf43c)))
            std::fprintf(stderr,"H5_CALL,%llu,%u,%04x\n",rrBegin,bank,unsigned(PC));
          rrStack=std::min(rrStack,unsigned(SP));''')
edit("tia/TIA.cxx",'extern bool rrTracing,rrActive;', 'extern bool h5WaitPending; extern unsigned long long h5WaitCycle; extern bool rrTracing,rrActive;')
edit("tia/TIA.cxx",'bool TIA::poke(uInt16 address, uInt8 value)\n{\n  updateEmulation();',r'''bool TIA::poke(uInt16 address, uInt8 value)
{
  updateEmulation();
  if(rrActive && (address&63)==2) { h5WaitPending=true; h5WaitCycle=mySystem->cycles(); }
  if(rrActive && (address&63)==1) std::fprintf(stderr,"H5_VBLANK_PRE,%llu,%u,%u\n",(unsigned long long)mySystem->cycles(),unsigned(myShadowRegisters[1]),unsigned(value));''')
edit("tia/TIA.cxx",'uInt8 TIA::peek(uInt16 address)\n{',r'''uInt8 TIA::peek(uInt16 address)
{
  if(rrActive && (address&15)>=8 && (address&15)<=13) std::fprintf(stderr,"H5_INPUT_READ,%llu,%u\n",(unsigned long long)mySystem->cycles(),unsigned(address&15));''')
edit("tia/TIA.cxx",'static void qualUpdate(const uInt8* m, unsigned long long frame) {',r'''static void qualUpdate(const uInt8* m, unsigned long long frame) {
  if(const char* tape=std::getenv("H5_TAPE")) {
    static FILE* f=std::fopen(tape,"rb"); if(!f) std::abort();
    static bool started=false;
    const unsigned start=std::getenv("H5_TAPE_TICK")?std::atoi(std::getenv("H5_TAPE_TICK")):0;
    if(!started && m[64] && m[22]==start) {started=true;std::fprintf(stderr,"H5_TAPE_START,%llu,%u,%u,%u\n",frame,unsigned(m[22]),unsigned(m[21]),unsigned(m[116]));}
    if(!started) {qualJoy=255;qualFire=1;return;}
    int j=std::fgetc(f),fire=std::fgetc(f);
    if(j>=0 && fire>=0) {qualJoy=j*16+15;qualFire=1-fire;return;}
    if(j>=0||fire>=0) std::abort();
  }
  if(std::getenv("H5_CAMPER")) {
    static const int dx[9]={0,1,-1,0,0,1,1,-1,-1},dy[9]={0,0,0,1,-1,1,-1,1,-1},j[9]={15,7,11,13,14,5,6,9,10};
    static const int aim[9]={-1,0,1,2,3,4,5,6,7},ax[8]={8,-8,0,0,6,6,-6,-6},ay[8]={2,2,12,-8,10,-6,10,-6};
    if(m[65]) {qualJoy=255;qualFire=(m[65]>=78 && frame%18>=9)?0:1;return;}
    if(frame%8) return;
    if(m[93]) {qualJoy=255;qualFire=1;return;}
    const double x=m[12],y=m[13];
    auto md=[&](double nx,double ny){double d=100;for(int k=0;k<2;k++)if(m[69+k]) d=std::min(d,std::max(std::abs(nx-(m[71+k]+5.0))-7.5,std::abs(ny+5.5-(m[73+k]+7.5))-13.5));return d;};
    auto hit=[&](double nx,double ny,int a){for(int k=0;k<2;k++)if(m[69+k]){double mx=m[71+k]+5,my=m[73+k];double xx=nx+ax[a],yy=ny+ay[a];if(xx<mx+8 && xx+8>mx && yy<my+16 && yy+8>my)return true;}return false;};
    qualFire=1;
    if(!m[20] && md(x,y)>=-1) {
      int first=-1;
      for(int k=1;k<9;k++)if(hit(x,y,aim[k])) {if(first<0)first=k;if(aim[k]==m[23]){first=k;break;}}
      if(first>=0){qualJoy=j[first]*16+15;qualFire=0;return;}
    }
    double best=-1e9;int bestk=0;
    for(int k=0;k<9;k++){
      double step=(dx[k]&&dy[k])?7.071:10.0;
      double nx=std::max(0.0,std::min(96.0,x+dx[k]*step)),ny=std::max(0.0,std::min(88.0,y+dy[k]*step)),d=md(nx,ny);
      int a=aim[k]<0?m[23]:aim[k];if(a<0||a>7)a=0;
      double score=-std::abs(nx-48)-std::abs(ny-44)+hit(nx,ny,a)*(m[20]?2:18)+std::min(d,10.0)*1.5;
      if(d<2)score-=(2-d)*70;
      if(m[20]>5 && d<7)score-=(7-d)*10;
      if(k==0&&(m[69]||m[70]))score-=2;
      if(score>best){best=score;bestk=k;}
    }
    qualJoy=j[bestk]*16+15;return;
  }''')
edit("tia/TIA.cxx",'          std::copy_n(record, sizeof(record), const_cast<uInt8*>(mem));',r'''          std::copy_n(record, sizeof(record), const_cast<uInt8*>(mem));
          if(!std::equal(record,record+117,mem)) std::abort();
          std::fprintf(stderr,"H5_FIXTURE_READBACK,%llu,",cabinFrameIndex+1);
          for(unsigned i=0;i<117;i++)std::fprintf(stderr,"%02x",unsigned(mem[i]));
          std::fprintf(stderr,"\n");''')
# Keep failures as failures, but collect complete observations when possible.
edit("System.cxx",'std::fprintf(stderr,"SAFE_FORBIDDEN_READ\\n"); std::abort();','std::fprintf(stderr,"SAFE_FORBIDDEN_READ\\n"); if(!std::getenv("H5_RECORD_GUARD_FAILURE")) std::abort();')

# Record halt completion itself, NOT the instruction-start observer (which runs before handleHalt).
edit("tia/TIA.cxx",'  mySubClock %= TIAConstants::CYCLE_CLOCKS;',r'''  mySubClock %= TIAConstants::CYCLE_CLOCKS;
  if(rrActive && h5WaitPending) {
    std::fprintf(stderr,"H5_RESUME,%llu,%llu\n",h5WaitCycle,(unsigned long long)mySystem->cycles());
    h5WaitPending=false;
  }''')

# Record all collision-register high bits and actual paddle/trigger result before open-bus low bits.
edit("tia/TIA.cxx",'  // Bits D5 .. D0 are floating',r'''  if(rrActive) std::fprintf(stderr,"H5_READ,%llu,%u,%u\n",(unsigned long long)mySystem->cycles(),unsigned(address&15),unsigned(result));
  // Bits D5 .. D0 are floating''')
edit("tia/TIA.cxx",'    cabinFieldCollision = 0;',r'''    if(rrActive) std::fprintf(stderr,"H5_CLATCH_ALL,%llu,%u,%u,%u,%u,%u,%u,%u,%u\n",cabinFrameIndex,unsigned(collCXM0P()),unsigned(collCXM1P()),unsigned(collCXP0FB()),unsigned(collCXP1FB()),unsigned(collCXM0FB()),unsigned(collCXM1FB()),unsigned(collCXBLPF()),unsigned(collCXPPMM()));
    cabinFieldCollision = 0;''')
edit("System.cxx",'  if(rrTracing||rrWatch) std::fprintf(stderr,"RR_R,',r'''  if(rrActive && ((addr&0x1283)==0x0280||(addr&0x1283)==0x0282))
    std::fprintf(stderr,"H5_RIOT_INPUT,%llu,%u,%u\n",(unsigned long long)myCycles,unsigned(addr&0x1283),unsigned(result));
  if(rrTracing||rrWatch) std::fprintf(stderr,"RR_R,''')
# Stop tracing immediately after a complete capture (gzip files already closed).
edit("tia/TIA.cxx",'          std::fprintf(stderr, "CABIN_MASK_COMPLETE\\n");',r'''          std::fprintf(stderr, "CABIN_MASK_COMPLETE\n");
          if(const char* done=std::getenv("H5_DONE")) {
            FILE* f=std::fopen(done,"wb");if(!f)std::abort();
            std::fputs("COMPLETE\n",f);std::fclose(f);
          }
          rrActive=false;
          unsetenv("RC1_REGISTERS");
          unsetenv("THECABIN_TIA_TRACE");''')
