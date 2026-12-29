$ErrorActionPreference='Stop'
Push-Location $PSScriptRoot
try {
$cmake="${env:ProgramFiles(x86)}/Microsoft Visual Studio/2022/BuildTools/Common7/IDE/CommonExtensions/Microsoft/CMake/CMake/bin/cmake.exe"
$xbe=$env:HOTD3_XBE
if ((Get-FileHash $xbe).Hash -ne '89A0E7778002205C114A91BC1797291344B2AFEEA8B5C7D5085CCE7E47DC71DE') {throw 'Unexpected XBE version'}
& $cmake -S . -B build/tools -G 'Visual Studio 17 2022' -A x64
if ($LASTEXITCODE) {throw 'CMake failed'}
& $cmake --build build/tools --config Release --parallel 4 --target hotd3recomp
if ($LASTEXITCODE) {throw 'Build failed'}
& ./build/tools/Release/hotd3recomp.exe $xbe generated --entries-file ../HOTD3-source/config/hotd3_entries.txt --hooks-file ../HOTD3-source/config/hotd3_hooks.txt
if ($LASTEXITCODE) {throw 'Recompiler failed'}
} finally {Pop-Location}

