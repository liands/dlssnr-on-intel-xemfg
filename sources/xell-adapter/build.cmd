@echo off


cl /nologo /std:c++20 /O2 /MT /W4 /WX /c xell_pacing.cpp

if errorlevel 1 exit /b 1

lib /nologo /DEF:libxell.def /MACHINE:X64 /OUT:nr_xell_exports.lib

if errorlevel 1 exit /b 1

link /nologo /DLL xell_pacing.obj nr_xell_exports.exp kernel32.lib /OUT:libxell.dll /IMPLIB:nr_xell_adapter.lib /DYNAMICBASE /NXCOMPAT /GUARD:CF
