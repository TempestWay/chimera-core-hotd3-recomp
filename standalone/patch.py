from pathlib import Path as P
b=P('build/standalone')
rt=P('../HOTD3-source/runtime/src')
pending={}
def mod(n,fn):
    p=b/'port'/n
    p.parent.mkdir(parents=True,exist_ok=True)
    s=fn((rt/n).read_text(encoding='utf8'))
    pending[p]=s
mod('kernel/ps.cpp',lambda s:'#include <setjmp.h>\n'+s.replace('struct ThreadExit {','static thread_local jmp_buf exit_to;\nstatic thread_local u32 exit_code;\nstruct ThreadExit {').replace('    try {','    if(!setjmp(exit_to)){').replace('catch (const ThreadExit& e) {','else {').replace('status = e.status;','status = exit_code;').replace('throw ThreadExit{a[0]};','exit_code=a[0]; longjmp(exit_to,1);'))
mod('kernel/objects.h',lambda s:s.replace('struct HostObject {','struct HostObject { virtual int kind() const {return 0;}'))
mod('kernel/io.cpp',lambda s:s.replace('struct File : HostObject {','struct File : HostObject { int kind() const override {return 1;}').replace('struct Symlink : HostObject {','struct Symlink : HostObject { int kind() const override {return 2;}').replace('return std::dynamic_pointer_cast<File>(handle_host(h));','auto v=handle_host(h); return v && v->kind()==1 ? std::static_pointer_cast<File>(v) : nullptr;').replace('auto s = std::dynamic_pointer_cast<Symlink>(handle_host(a[0]));','auto v=handle_host(a[0]); auto s=v && v->kind()==2 ? std::static_pointer_cast<Symlink>(v) : nullptr;'))
def gl(s):
    s=s.replace('#include <epoxy/egl.h>','')
    s=s[:s.index('#ifdef _WIN32',s.index('namespace gl {',s.index('entry points')))] + '''void set_share(void*,void*,void*){}
bool shared(){return true;}
bool create_context(){return glad_glGetString!=nullptr;}
''' + s[s.rindex('#endif  // _WIN32')+len('#endif  // _WIN32'):]
    return s[:s.index('#ifdef _WIN32',s.index('namespace hotd3'))]+s[s.index('#endif  // _WIN32')+len('#endif  // _WIN32'):]
mod('gpu/gl_device.cpp',gl)
mod('gpu/nv2a.cpp',lambda s:'#include "gpu/gl_device.h"\n'+s)
def overlay(n,fn):
    p=b/'port'/n
    pending[p]=fn(pending[p])
def io(s):
    a,s=s.split('namespace fs = std::filesystem;')
    for name,rep in [('::open(','disk::op('),('::close(','disk::close('),('::stat(','disk::statfile('),('::fstat(','disk::fstat('),('pread(','disk::readat('),('pwrite(','disk::writeat('),('ftruncate(','disk::truncate('),('::fsync(f->fd)','(void)0')]:
        s=s.replace(name,rep)
    return '#include "disk.hpp"\n'+a+'namespace fs = ::disk;'+s
def arcade_io(s):
    s=s[:s.index('bool make_uncensored_evtbl(')]+s[s.index('bool resolve_object_path('):]
    s=s.replace('::hotd3::audio::custom_music::patched_bgm','').replace('::hotd3::staff_credits::patched_spr','').replace('maybe_uncensored','')
    return io(s)
overlay('kernel/io.cpp',arcade_io)
overlay('kernel/ps.cpp',lambda s:s[:s.index(' catch (const GuestLongjmp')]+s[s.index('\n    if (trace_enabled())',s.index(' catch (const GuestLongjmp')):])
overlay('gpu/gl_device.cpp',lambda s:s.replace('__builtin_cpu_supports("sse4.1")','false').replace('epoxy_has_gl_extension(', 'wb_extension(').replace('#include <epoxy/gl.h>','#include <epoxy/gl.h>\nstatic bool wb_extension(const char*){return false;}'))
overlay('gpu/nv2a.cpp',lambda s:'#include "machine.h"\n'+s.replace("det_vblank_time(s64(n * 1'000'000'000ull / 60));",'').replace("        vblank_tick();","        vblank_tick();\n        wb::vblank(g_display_start);",1))
mod('audio/apu.cpp',lambda s:'#include "machine.h"\n'+s.replace('#include "apu.h"','#include "audio/apu.h"').replace('if (g_stream) SDL_PutAudioStreamData(g_stream, pcm, frames * 4);','wb::audio(pcm,frames);').replace('if (play) {','if (false) {').replace('if (g_stream && queued == 0)', 'if (false)').replace('if (g_stream) SDL_PutAudioStreamData','if (false) SDL_PutAudioStreamData'))
mod('det.cpp',lambda s:s[:s.index('void pace(')]+'void pace(int64_t){}\n'+s[s.index('void wait_gate()'):])
xbe=P('../HOTD3-source/common/xbe.cpp').read_text()
p=b/'port/xbe.cpp'
s='#include "disk.hpp"\n'+xbe[:xbe.index('    std::ifstream f(')]+'''    Xbe x;
    int fd=disk::op(path.c_str(),O_RDONLY);
    if(fd<0){err="XBE missing";return std::nullopt;}
    x.data_.resize(disk::handles.at(fd)->size);
    if(disk::readat(fd,x.data_.data(),x.data_.size(),0)!=(long)x.data_.size()){err="XBE read";return std::nullopt;}
    disk::close(fd);
'''+xbe[xbe.index('    const auto& d = x.data_;'):]
if not p.exists() or p.read_text()!=s:p.write_text(s)
mod('io/jvs.cpp',lambda s:(s[:s.index('void script_tick(')]+'void script_tick(uint64_t){}\n'+s[s.index('void set_ai_gun('):]).replace('#include "jvs.h"','#include "io/jvs.h"').replace('#include "input.h"','#include "io/input.h"'))
# Latch both local guns. Preserve press timestamps used to distinguish play from attract.
def local_pads(s):
    a=s.index('    if (netplay::sync_active()) {',s.index('void det_latch('))
    b=s.index('        static bool was_off',a)
    s=s[:a]+'    {\n'+s[b:]
    a=s.index('static void auto_start(')
    s=s[:a]+s[s.index('void det_latch(',a):]
    return '\n'.join(l for l in s.splitlines() if 'HOTD3_TEST_AUTOSTART' not in l)
overlay('io/jvs.cpp',local_pads)
mod('gpu/gl_backend.cpp',lambda s:s.replace('SDL_InitSubSystem(SDL_INIT_VIDEO);','').replace('SDL_GetDesktopDisplayMode(SDL_GetPrimaryDisplay())','nullptr'))
mod('io/baseboard.cpp',lambda s:s[:s.index('void ensure_backup()')].replace('#include "baseboard.h"','#include "io/baseboard.h"')+'''// SRAM and EEPROM are held in the guest for this session.
void ensure_backup(){g_backup_ready=true;}
void save_file(const std::string&,const std::vector<uint8_t>&){}
'''+s[s.index('// ---',s.index('void save_file(')):])

overlay('gpu/gl_device.cpp',lambda s:s+'\nnamespace hotd3::gpu::dev { void forget_gl(){g_src_programs.clear();g_pending.clear();} }\n')

mod('gpu/smaa.cpp',lambda s:s+'\nnamespace hotd3::gpu::smaa { void forget_gl(){g=State{};} }\n')
def restore_backend(s):
    s=s.replace('bool g_active = false;', 'static unsigned wb_generation=0;\nbool g_active = false;')
    for var in ('prog','last'):
        key=next(l.strip() for l in s.splitlines() if l.strip().startswith('static ') and l.strip().endswith(' '+var+('{};' if var=='last_slice' else ';')))
        s=s.replace(key,key+f'\n    static unsigned seen_{var}=0; if(seen_{var}!=wb_generation){{seen_{var}=wb_generation;{var}={{}};}}')
    return 'void wb_finish();\nvoid wb_transfer(unsigned,int,int,unsigned*,bool,bool);\n'+s+'\n#include "restore.inc"\n'
overlay('gpu/gl_backend.cpp',restore_backend)
# miniBox keeps PRNGs in the save state and reads SPR.AFS from the mounted disc.
mod('ai_player.cpp',lambda s:s.replace('std::random_device{}()', '0x484f5444u'))
mod('hooks.cpp',lambda s:s.replace('uint32_t(std::chrono::steady_clock::now().time_since_epoch().count()) ^ uint32_t(std::random_device{}())', '0x484f5433u'))
def art(s):
    src='''std::ifstream in("work/fs/FS/SPR.AFS", std::ios::binary);
    const std::vector<uint8_t> afs((std::istreambuf_iterator<char>(in)), {});'''
    dst='''std::vector<uint8_t> afs;
    if(auto it=disk::files.find("work/fs/FS/SPR.AFS");it!=disk::files.end() && it->second.size<=64u<<20){
        afs.resize(it->second.size);
        if(disk::disc_read(it->second,afs.data(),afs.size(),0)!=afs.size())afs.clear();
    }'''
    assert s.count(src)==2
    return '#include "disk.hpp"\n'+s.replace(src,dst).replace('std::thread(load_grade_pics).detach();','load_grade_pics();').replace('std::thread(load_title_swaps).detach();','load_title_swaps();').replace('stbi_write_png(path.c_str(), int(t.w), int(t.h), 4, px.data(), int(t.w) * 4);','(void)0;')
overlay('gpu/gl_backend.cpp',art)
for dest,text in pending.items():
    if not dest.exists() or dest.read_text(encoding='utf8',errors='replace')!=text:dest.write_text(text,encoding='utf8')

# Reuse the upstream importer and format checks. FATX data stays on the mounted disc.
src=(rt/'install.cpp').read_text(encoding='utf8')
def between(a,b):return src[src.index(a):src.index(b,src.index(a))]
importer='using namespace hotd3;\n'+between('using u8 =','Progress g_progress')+between('struct Sha1','std::string sha1_file')+between('// ---------------------------------------------------------------- DES','bool read_pic')
importer+='bool read_pic(const string& path,vector<u8>& out,string& err){\n'+between('    mz_zip_archive z','// ---------------------------------------------------------------- FATX')
importer=importer.replace('size_t size = 0;', 'if(mz_zip_reader_is_file_a_directory(&z,i)) continue; mz_zip_archive_file_stat info{}; if(!mz_zip_reader_file_stat(&z,i,&info)||info.m_uncomp_size>4096) return mz_zip_reader_end(&z),false; size_t size = 0;')
importer=importer.replace('d.hunk_bytes =','if(h->hunkbytes<2448||h->hunkbytes%2448)return false; d.hunk_bytes =').replace('std::vector<u8> dir(root_size);','if(root_size>1048576)return {}; std::vector<u8> dir(root_size);').replace('        IsoFile f;', '        if(len<33||o+len>dir.size()||dir[o+32]>len-33)return {}; IsoFile f;')
p=b/'import.inc'
if not p.exists() or p.read_text()!=importer:p.write_text(importer)

