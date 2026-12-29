from pathlib import Path as P
import struct, subprocess, sys
from shutil import copyfile

b=P('build/standalone').resolve()
d=P('build/roms').resolve()
runner=P(r'H:\EMULADORES\chimera Nightly 2026-12-12 (414da0c9)\bin\chimera-run.exe')
core=b/'dev.chimeraCore'
copyfile(b.parent/'hotd3-recomp.chimeraCore',core)
proj=b/'test-aim.chimeraProject'
movie=b/'test-aim.txt'
def frame(i):
    if i<1550:
        btn='..S.' if i%100<6 else 'T...' if i%100 in range(50,54) else '....'
        return f'|.|-5743,22,{btn}|0,0,....|\n'
    i-=1550
    x,y=[(136,158),(497,126),(215,339),(411,369),(300,240),(366,210),(320,240)][i//18%7]
    btn='T...' if i%18 in range(4,7) else '.R..' if i%126 in range(108,121) else '....'
    return f'|.|{round(x*20000/639)-9999},{round(y*20000/479)-9999},{btn}|0,0,....|\n'

n=int(sys.argv[1])
movie.write_text(''.join(map(frame,range(n))))
if proj.exists():proj.unlink()
subprocess.run([runner,'--new-project',proj,core,'--file',f'pic={d}/hotd3.zip','--file',f'disc={d}/gdx-0001.chd','--movie',movie,'--settings',sys.argv[3] if len(sys.argv)>3 else '{}'],check=True)
args=[runner,'--project',proj,core,'--files',d,'--frames',str(n),'--dump','Status=play.bin','--gpu']
if n:args+=['--screenshot',str(n-1)+'=play.tga']
with (b/'play.log').open('wb') as f:
    subprocess.run(args,cwd=b,timeout=int(sys.argv[2]),stdout=f,stderr=f,check=True)
status=struct.unpack('<12I',(b/'play.bin').read_bytes())
print(status)
assert status[0]==n and status[3]==1

