$ErrorActionPreference='Stop';$env:PYTHONUTF8='1';$env:BLENDERMCP_NO_UPDATE_CHECK='1';$d=$PSScriptRoot; & 'D:/Software/Blender Foundation/Blender 5.0/blender.exe' -b --factory-startup --disable-autoexec -t 3 "$d/../P05_Finish_V04.blend" --python-exit-code 1 --python "$d/pair.py" *> "$d/pair.log";gc "$d/pair.log" -Tail 12;exit $LASTEXITCODE

