$ErrorActionPreference='Stop';$env:PYTHONUTF8='1';$d=$PSScriptRoot;$mode=$args[0];$source="$d/../../V04/M01_A_V04.blend";if($mode -eq 'verify'){$source="$d/../M01_A_V05_MELDAN.blend"}
& 'D:/Software/Blender Foundation/Blender 5.0/blender.exe' -b --factory-startup --disable-autoexec -t 12 $source --python-exit-code 1 --python "$d/brand.py" -- @args 2>&1 |Tee-Object -FilePath "$d/$mode.log"|Select-String 'M05:|Saved:|Error|Traceback|line |Exception|Time: [0-9]+:'
if($LASTEXITCODE -ne 0){exit $LASTEXITCODE}
