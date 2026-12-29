#pragma once
#include <setjmp.h>
#include <cstdlib>
namespace hotd3 {
struct JumpScope {
    static inline thread_local JumpScope* current=nullptr;
    JumpScope* prev=current;
    jmp_buf buf;
    JumpScope(){current=this;}
    ~JumpScope(){current=prev;}
};
inline void resume(unsigned target){
    if(target!=0x11b073u||!JumpScope::current)std::abort();
    longjmp(JumpScope::current->buf,1);
}
}
