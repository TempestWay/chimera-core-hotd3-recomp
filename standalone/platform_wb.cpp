#include "hotd3/helpers.h"
#include "platform.h"
#include "det.h"
#include "io/outputs.h"
#include "io/input.h"
#include "netplay.h"
#include "gpu/device.h"
#include "profiler.h"
#include "log.h"
#include <thread>
namespace hotd3 {
static bus::Device ports[32];
static unsigned count;
void mmio::register_ports(uint32_t base,uint32_t n,const char*,ReadFn rd,WriteFn wr,void* ctx){
    if(count==32)abort();
    ports[count++]={base,n,rd,wr,ctx};
}
u32 port_in(Cpu&,u32 p,unsigned size){
    for(auto& d:ports)if(p-d.base<d.size&&d.read)return d.read(d.context,p,size);
    return size==1?255:size==2?65535:~0u;
}
void port_out(Cpu&,u32 p,u32 v,unsigned size){
    for(auto& d:ports)if(p-d.base<d.size&&d.write)return d.write(d.context,p,v,size);
}
namespace platform{
int open_file_count(){return 0;}
void sleep_for(std::chrono::nanoseconds d){if(d.count()>0)std::this_thread::sleep_for(d);}
void sleep_until(std::chrono::steady_clock::time_point t){std::this_thread::sleep_until(t);}
void set_thread_priority(Priority){}
bool coarse_sleep(){return false;}
double memory_mb(){return 256;}
void relaunch(bool,bool){fprintf(stderr,"[core] guest reboot requested\n");}
}
namespace log{
double uptime(){return det::now_ns()/1e9;}
void on_crash(void(*)()){}
void end(const char*){}
}
namespace profiler{void thread_start(const char*){} void vblank(long){}}
namespace netplay{
bool pause_from_peer(){return false;}
bool sync_active(){return false;}
bool in_game(){return false;}
bool is_host(){return true;}
bool pause_wanted(){return false;}
void set_pause_wanted(bool){}
int my_player(){return 0;}
void sync_frame(uint64_t,io::PadFrame*){}
}
namespace io::input{
void set_shared_start_blocked(int,bool){}
double take_loop_gap_ms(){return 0;}
void test_gun_error(float& x,float& y){x=y=0;}
void calibration_offset(int,float& x,float& y){x=y=0;}
void set_calibration_offset(int,float,float){}
void rumble(int,float,float,int){}
void trigger_weapon(int,int,bool){}
}
namespace io::outputs{void set(Id,int){}void set_paused(bool){}void jvs_general(const uint8_t*,size_t){}}
}
using Big=unsigned __int128;
extern "C" Big __udivti3(Big a,Big b){
    if(!b)abort();
    Big q=0,shift=1;
    while(b<=a/2){b<<=1;shift<<=1;}
    while(shift){if(a>=b){a-=b;q|=shift;}shift>>=1;b>>=1;}
    return q;
}
extern "C" __int128 __divti3(__int128 a,__int128 b){
    Big q=__udivti3(a<0?-Big(a):Big(a),b<0?-Big(b):Big(b));
    return (a<0)!=(b<0)?-q:q;
}

#include "audio/pad_speaker.h"
#include "audio/custom_music.h"
#include "gpu/ai_subtitles.h"
#include "staff_credits.h"
#include "install.h"
#include "io/jvs.h"
#include <strings.h>

// The core has no SDL event loop. Use virtual time for the arcade callbacks.
extern "C" Uint64 SDL_GetTicksNS(){return hotd3::det::now_ns();}
extern "C" SDL_Locale** SDL_GetPreferredLocales(int* count){*count=0;return nullptr;}
extern "C" void SDL_free(void* p){free(p);}
extern "C" int SDL_strcasecmp(const char* a,const char* b){return strcasecmp(a,b);}
namespace hotd3 {
namespace install { std::string xbe_name(){return "hod3xb.xbe";} }
namespace io::input {
void set_shells(int,int){}
void feedback(int,bool,bool){}
Uint64 last_start_ns(int p){return net_start_ns(p);}
Uint64 last_reload_ns(int p){return net_reload_ns(p);}
}
namespace netplay {
Role game_role(){return Role::None;}
bool streaming(){return false;}
int remote_player(){return 1;}
void sync_mark_played(){}
void sync_mark_game_end(){}
void host_audio(const int16_t*,int){}
}
namespace staff_credits {
void roll_hook(Cpu&){}
void per_vblank(){}
}
namespace gpu::ai_subtitles {
void show(const std::string&,double,int){}
void cut(){}
void preload(){}
bool picture(const std::vector<uint8_t>*&,int&,int&,float&,float&,uint64_t&){return false;}
}
namespace audio::pad_speaker {
void set_characters(char,char){}
void set_player_state(int,bool,bool){}
void add(int,const float*,int,float){}
void note(int,Event){}
void flush(){}
bool enabled(){return false;}
void end_frame(int){}
int tag_voice(bool,bool,uint32_t,uint32_t,bool,bool,uint32_t){return -1;}
}
namespace audio::custom_music {
void mix_voices(float*,int,float){}
bool play_voice(int){return false;}
}
}
#include "gpu/crosshair_image.h"
namespace hotd3::gpu::crosshair {
void offset(int,float& x,float& y){x=y=0;}
bool sharp(int){return false;}
void set_reload(int,bool){}
int source_height(int){return 0;}
const std::vector<uint8_t>* source_rgba(int,int&,int&,uint64_t&){return nullptr;}
}
namespace hotd3::io::input {bool crosshair(int,float&,float&){return false;}}
namespace hotd3::platform {
bool make_sparse(int){return false;}
bool free_zero_range(int,long long,long long){return false;}
void relaunch(bool){fprintf(stderr,"[HOTD3] reboot requested\n");}
void relaunch_launcher(){}
void unset_env(const char* name){unsetenv(name);}
}
