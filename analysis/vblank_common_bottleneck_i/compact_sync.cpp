// Analysis-only driver for exact frozen OPT II original opcode interpreter.
// Hypothetical M/N/S timings are arithmetic, never emitted as 6502 code.
#define main upstream_main
#include "core/subroutine_rr2.cpp"
#undef main
#include <map>
#include <cassert>
struct Stat{int worst=0,least=999,most=-999;long slower=0,faster=0;long sum=0;std::array<int,3>witness{};void add(int old,int now,int path,int len,int rng){int d=old-now;least=std::min(least,d);most=std::max(most,d);sum+=d;slower+=d<0;faster+=d>0;if(now>worst){worst=now;witness={path,len,rng};}}};
int main(){R rom=loadrom("results/build/OPT_II.bin");std::array<U,144>oracle;std::ifstream f("core/prefix_oracle.bin",std::ios::binary);f.read((char*)oracle.data(),oracle.size());assert(f.gcount()==144);int entry=0xf33c;auto read=[&](int a){return rom[4096+(a&4095)];};int mx[11]={};for(int d=0;d<11;d++)for(int i=0;i<16;i++)mx[d]=std::max(mx[d],int(read(entry+16*i+(i<8?d:12-d))));std::map<std::string,Stat> st;std::array<int,3>count={};long n=0;int m129=0;
 for(int path=0;path<16;path++)for(int len=0;len<=oracle[path];len++)for(int rng=0;rng<256;rng++){
  Cpu c{rom};c.m.fill(0x5a);int owner=path/8;c.x=owner;c.m[0x1f]=owner;c.m[owner]=path*16;c.m[2+owner]=len;c.m[21]=rng;int ca=c.call(0xf14b);int rand=(rng>>1)^((rng&1)?0xb4:0),start=rand&7;int mask=0;for(int z=0;z<8;z++)if(z!=path%8&&oracle[16+8*path+z]>=len)mask|=1<<z;
  int pop=__builtin_popcount((unsigned)mask);count[std::min(2,pop)]++;int expected=path;int misses=0;if(mask){while(!(mask&(1<<((start+misses)&7))))misses++;expected=owner*8+((start+misses)&7);}assert(c.m[owner]==expected*16&&c.m[21]==rand&&c.x==owner);int sa=c.call(0xf191);int old=ca+sa;int sm=0,sn=0,ss=0,aff=0,cap=0;
  if(pop>1){int prior=20+14*misses;if(mask==129){m129++;sm=prior-(start==0?13:17);}else sm=-5;
   int tail=mask&(255<<start),v=tail?tail:mask;int bit=__builtin_ctz((unsigned)v);assert(bit==expected%8);int cost=(v&15)?28:41;if(!tail)cost+=2;sn=prior-cost;}
  if(len){int d=0;for(int j=0;j<11;j++)if(mx[j]<len)d=j;int skip=0;for(int j=1;j<=d;j++){int idx=expected*16+(owner?12-j:j);skip+=13+(((entry^(entry+idx))&0xff00)!=0);assert(read(entry+idx)<len);}ss=skip-(owner?21:12);}
  if(len){int d=(3*len+9)/16;int skip=0;for(int j=1;j<=d;j++){int idx=expected*16+(owner?12-j:j);skip+=13+(((entry^(entry+idx))&0xff00)!=0);assert(read(entry+idx)<len);}int idx=expected*16+(owner?12-d:d);while(read(entry+idx+(owner?-1:1))<len)idx+=owner?-1:1;assert(c.m[4+owner]==idx);aff=skip-(owner?23:19);}
  if(len){int d=std::min(6,(len-1)/4);int skip=0;for(int j=1;j<=d;j++){int idx=expected*16+(owner?12-j:j);skip+=13+(((entry^(entry+idx))&0xff00)!=0);assert(read(entry+idx)<len);}int idx=expected*16+(owner?12-d:d);while(read(entry+idx+(owner?-1:1))<len)idx+=owner?-1:1;assert(c.m[4+owner]==idx);cap=skip-(owner?17:13)-(len>=25);}
  st["cap_defer"].add(old,old-cap-(len?(owner?10:11):0),path,len,rng);st["defer"].add(old,old-(len?(owner?6:11):0),path,len,rng);st["cap"].add(old,old-cap,path,len,rng);st["capN"].add(old,old-cap-sn,path,len,rng);st["affine"].add(old,old-aff,path,len,rng);st["affineN"].add(old,old-aff-sn,path,len,rng);st["base"].add(old,old,path,len,rng);st["M"].add(old,old-sm,path,len,rng);st["N"].add(old,old-sn,path,len,rng);st["S"].add(old,old-ss,path,len,rng);st["MS"].add(old,old-sm-ss,path,len,rng);st["NS"].add(old,old-sn-ss,path,len,rng);n++;
 }
 assert(n==176128&&st["base"].worst==355);std::cout<<"{\"cases\":"<<n<<",\"no_alt\":"<<count[0]<<",\"singleton\":"<<count[1]<<",\"multi\":"<<count[2]<<",\"mask129\":"<<m129<<",\"options\":{";bool first=true;for(auto& [name,a]:st){if(!first)std::cout<<",";first=false;std::cout<<"\""<<name<<"\":{\"joint_max\":"<<a.worst<<",\"min_saving\":"<<a.least<<",\"max_saving\":"<<a.most<<",\"sum_savings\":"<<a.sum<<",\"slower\":"<<a.slower<<",\"faster\":"<<a.faster<<",\"worst\":["<<a.witness[0]<<","<<a.witness[1]<<","<<a.witness[2]<<"]}";}std::cout<<"}}\n";
}
