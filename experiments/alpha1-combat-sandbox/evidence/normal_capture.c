#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <unistd.h>
/* Observe normal SDL_RenderPresent, inject ordinary SDL keyboard events.
   No ROM/RAM patch, no debugger stepping. Captures are software SDL output. */
static unsigned frame;
static void *joystick;
int SDL_InitSubSystem(unsigned flags){
 
 int(*real)(unsigned)=dlsym(RTLD_NEXT,"SDL_InitSubSystem"); int rc=real(flags); static int active;
 if((flags&0x200) && !joystick && !active){active=1;
 int(*attach)(int,int,int,int)=dlsym(RTLD_NEXT,"SDL_JoystickAttachVirtual");
 void*(*openjoy)(int)=dlsym(RTLD_NEXT,"SDL_JoystickOpen");
 int i=attach(0,2,1,0);if(i>=0)joystick=openjoy(i);
 fprintf(stderr,"ALPHA virtual joystick index=%d handle=%p\n",i,joystick);active=0;}
 return rc;
}
static void key(int scan,int code,int down){
 if(joystick && (scan==80 || scan==44)){
  int(*axis)(void*,int,short)=dlsym(RTLD_NEXT,"SDL_JoystickSetVirtualAxis");
  int(*button)(void*,int,unsigned char)=dlsym(RTLD_NEXT,"SDL_JoystickSetVirtualButton");
  if(scan==80)axis(joystick,0,down?-32768:0);else button(joystick,0,down);
  return;
 }
 unsigned char e[56]={0}; unsigned type=down?0x300:0x301;
 memcpy(e,&type,4);e[12]=down;memcpy(e+16,&scan,4);memcpy(e+20,&code,4);
 int(*push)(void*)=dlsym(RTLD_NEXT,"SDL_PushEvent");push(e);
}
void SDL_RenderPresent(void *renderer){
 void(*real)(void*)=dlsym(RTLD_NEXT,"SDL_RenderPresent");
 int(*size)(void*,int*,int*)=dlsym(RTLD_NEXT,"SDL_GetRendererOutputSize");
 int(*read)(void*,void*,unsigned,void*,int)=dlsym(RTLD_NEXT,"SDL_RenderReadPixels");
 int w=0,h=0; size(renderer,&w,&h);frame++;
 const char *mode=getenv("ALPHA_CASE");if(!mode)mode="death";
 if(!strcmp(mode,"hit")){
   if(frame==12)key(80,1073741904,1);
   if(frame==22)key(80,1073741904,0);
   if(frame==22 || frame==85)key(224,1073742048,1);
   if(frame==28 || frame==92)key(224,1073742048,0);
 }

 if(!strcmp(mode,"death")){
  if(frame==180){key(79,1073741903,1);key(224,1073742048,1);}
  if(frame==195){key(79,1073741903,0);key(224,1073742048,0);}
 }
 if(!strcmp(mode,"up") || !strcmp(mode,"down") || !strcmp(mode,"right")){
  int scan=!strcmp(mode,"up")?82:!strcmp(mode,"down")?81:79;
  int code=scan==82?1073741906:scan==81?1073741905:1073741903;
  if(frame==12)key(scan,code,1);
  if(frame==22){key(scan,code,0);key(224,1073742048,1);}
  if(frame==28)key(224,1073742048,0);
 }
 if(frame==210)key(59,1073741883,1);
 if(frame==218)key(59,1073741883,0);
 if(frame%5==0 && w>0 && h>0){
   unsigned char *pixels=malloc((size_t)w*h*3);
   if(read(renderer,0,0x17101803,pixels,w*3)==0){
     char path[512];snprintf(path,sizeof(path),"%s/%s-%04u.ppm",getenv("ALPHA_CAPTURE_DIR"),mode,frame);
     FILE*f=fopen(path,"wb");if(f){fprintf(f,"P6\n%d %d\n255\n",w,h);fwrite(pixels,3,(size_t)w*h,f);fclose(f);}
   }free(pixels);
 }
 real(renderer);
 if(frame>=260) _exit(0);
}
