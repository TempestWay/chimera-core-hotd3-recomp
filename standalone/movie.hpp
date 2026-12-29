#pragma once


#include <cmath>
namespace disk { std::map<std::string,std::string> metadata(const char*,bool); }

namespace wb {
using namespace hotd3;
static int width=640,height=480;
static std::vector<unsigned> pixels,scratch;
static int mask=3,fast=0;
static float cursorSize=1;
static unsigned rgb[2]={0xff2828,0x288cff};
static void configureMovie(){
    auto opts=disk::metadata("settings",false);

    // Only pass the declared settings into the recomp.
    for(auto name:{"res_scale","widescreen","wide_hud","anisotropic","smaa","crosshair","crosshair_size","region","language","free_play","ga_difficulty","ga_initial_life","ga_max_life","ga_blood","ga_violence","ga_advertise","cheat_ammo","cheat_lives","cheat_instant_reload","cheat_turbo"}){
        auto value=opts[name];if(value.empty())continue;
        std::string env="HOTD3_";for(char c:std::string(name))env+=char(toupper(c));
        setenv(env.c_str(),value.c_str(),1);
    }
    fast=std::clamp(atoi(opts["cheat_fast_forward"].c_str()),0,8);

    auto number=[&](const char* key,float def){return opts[key].empty()?def:float(atof(opts[key].c_str()));};

    cursorSize=std::clamp(number("crosshair_size",1),0.25f,4.f);
    auto mode=opts["crosshair"];
    mask=(mode=="off"||mode=="none")?0:mode=="p1"?1:mode=="p2"?2:3;
    gpu::pgraph::glb::configure();

    height=480*std::clamp(int(number("res_scale",1)),1,8);
    width=std::min(8960,2*int(std::lround(height*2./3/gpu::pgraph::glb::widescreen_factor())));
    pixels.resize(width*height);

}
static void blit(const unsigned* src,int w,int h){
    if(w==width&&h==height){memcpy(pixels.data(),src,w*h*4);return;}
    for(int y=0;y<height;y++){
        auto line=src+(y*h/height)*w;
        for(int x=0;x<width;x++)pixels[y*width+x]=line[x*w/width];
    }
}
static void capture(unsigned addr){
    namespace glb=gpu::pgraph::glb;
    glb::DisplayFrame f;
    if(glb::display_frame(addr,f)){
        if(f.fence)glDeleteSync(reinterpret_cast<GLsync>(uintptr_t(f.fence)));
        const bool cpu=f.ram_sparse&&glb::sparse_ram_hash(addr,f.bytes)!=f.ram_sparse;
        if(!cpu&&f.tex&&f.w>0&&f.h>0&&f.w<=9000&&f.h<=4096){
            bool exact=f.w==width&&f.h==height;
            if(!exact)scratch.resize(f.w*f.h);
            glGetTextureImage(f.tex.id,0,GL_BGRA,GL_UNSIGNED_BYTE,f.w*f.h*4,exact?pixels.data():scratch.data());
            if(!exact)blit(scratch.data(),f.w,f.h);
            glb::display_done(f.slot,0);return;
        }
        glb::display_done(f.slot,0);
    }
    if(addr&&addr<=mem::kRamSize-640*480*4)blit(reinterpret_cast<unsigned*>(g_mem+addr),640,480);
    else std::fill(pixels.begin(),pixels.end(),0);
}
static void drawCursor(int p,int ax,int ay){
    if(!(mask&(1<<p)))return;

    int x=int(std::lround(ax*(width-1)/639.)),y=int(std::lround(ay*(height-1)/479.));
    auto dot=[&](int dx,int dy,unsigned color){
        if(unsigned(x+dx)<unsigned(width)&&unsigned(y+dy)<unsigned(height))pixels[(y+dy)*width+x+dx]=color|0xff000000;
    };
    int size=std::max(8,int(cursorSize*height*.05f+.5f));
    int t=size/36;
    for(int i=-size/2;i<=size/2;i++)for(int j=-t;j<=t;j++){
        dot(i,j,rgb[p]);dot(j,i,rgb[p]);
    }
}
}

