package main
import (
 "fmt"; "os"; "bufio"; "encoding/json"
 "github.com/jetsetilly/gopher2600/cartridgeloader"
 "github.com/jetsetilly/gopher2600/debugger/govern"
 "github.com/jetsetilly/gopher2600/environment"
 "github.com/jetsetilly/gopher2600/hardware"
 "github.com/jetsetilly/gopher2600/hardware/riot/ports"
 "github.com/jetsetilly/gopher2600/hardware/riot/ports/plugging"
 "github.com/jetsetilly/gopher2600/hardware/television"
 "github.com/jetsetilly/gopher2600/hardware/television/frameinfo"
)
type Case struct { Mode,Route,Vine,Phase,Fire,X,Y,Key int }
type Frame struct { Lines,VB,OS,Stack,N int }
type sink struct { f Frame }
func (s *sink) NewFrame(f frameinfo.Current) error {s.f.Lines=f.TotalScanlines;return nil}
func ok(e error){if e!=nil{panic(e)}}
func main(){
 data,e:=os.ReadFile(os.Args[2]);ok(e)
 var cs []Case;ok(json.Unmarshal(data,&cs))
 tv,e:=television.NewTelevision("NTSC");ok(e);tv.SetFPSLimit(false)
 v,e:=hardware.NewVCS(environment.MainEmulation,tv,nil,nil);ok(e)
 c,e:=cartridgeloader.NewLoaderFromFilename(os.Args[1],"F6","AUTO",nil);ok(e);ok(v.AttachCartridge(c,nil))
 s:=&sink{};tv.AddFrameTrigger(s)
 w:=bufio.NewWriterSize(os.Stdout,1<<20);defer w.Flush()
 var last int; var n int
 pos,branch,gate,maxStack:=-1,-1,-1,0
 lastFrame:=-1; prevSlice:=0
 ok(v.Run(func()(govern.State,error){
  c:=tv.GetCoords();bank:=v.Mem.Cart.GetBank(0x1000).Number
  pc:=v.CPU.PC.Value()
  if v.CPU.Jammed{return govern.Ending,fmt.Errorf("CPU jam")}
  ram:=v.Mem.RAM.RAM
  if t:=int(v.CPU.SP.Value());t>=0xf0 && 255-t>maxStack{maxStack=255-t}
  if bank==3&&pc==0xf19c{branch=0}; if bank==2&&pc==0xf0d6{branch=1}
  if bank==3&&pc==0xf1a7||bank==2&&pc==0xf0e1{gate=int(v.CPU.X.Value())}
  if pc==0xf000&&bank==3&&c.Frame!=lastFrame&&c.Frame>=8{
   if n>0{
    fmt.Fprintf(w,"%d %d %d %d %d %d %d %d %d %d %d %d\n", n-1,ram[0xc],ram[0xd],ram[0x18],ram[0x1a],ram[0x21],branch,gate,s.f.Lines,ram[0x41],maxStack,prevSlice)
   }
   if n==len(cs){return govern.Ending,nil}
   t:=cs[n]
   for j:=0;j<117;j++{ram[j]=0}
   ram[0xc0-0x80]=1
   ram[0xf4-0x80]=byte(t.Mode*64)
   ram[0x95-0x80]=0x57
   ram[0x8c-0x80]=byte(t.X);ram[0x8d-0x80]=byte(t.Y)
   ram[0x98-0x80]=128;ram[0x9a-0x80]=128
   ram[0xa1-0x80]=byte(t.Phase)
   ram[0x88-0x80]=40;ram[0x89-0x80]=40
   ram[0xda-0x80]=100;ram[0xdb-0x80]=100
   ram[0x97-0x80]=1
   if t.Route==1 {ram[0xc5-0x80]=2;ram[0xc6-0x80]=2;ram[0xc8-0x80]=0;ram[0xc9-0x80]=96;ram[0xcb-0x80]=80;ram[0xcc-0x80]=80}
   if t.Vine>0 {ram[0x82-0x80]=4;ram[0x84-0x80]=3}
   for _,z:=range []struct{ mask int; ev ports.Event }{{1,ports.Fire},{16,ports.Up},{32,ports.Down},{64,ports.Left},{128,ports.Right}} {
    k:=t.Key|t.Fire
    if (k^last)&z.mask==0 {continue}
    on:=k&z.mask!=0
    var e ports.EventData=on
    if z.ev!=ports.Fire {e=ports.DataStickFalse;if on{e=ports.DataStickTrue}}
    b,err:=v.Input.HandleInputEvent(ports.InputEvent{Port:plugging.PortLeft,Ev:z.ev,D:e});ok(err);if !b{panic("unhandled")}
   }
   last=t.Key|t.Fire
   pos=c.Frame;lastFrame=pos;prevSlice=c.Scanline
   n++;branch=-1;gate=-1;maxStack=0
  }
  return govern.Running,nil
 }))
}
