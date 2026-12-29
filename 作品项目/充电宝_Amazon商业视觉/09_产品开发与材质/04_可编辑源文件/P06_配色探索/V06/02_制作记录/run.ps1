$ErrorActionPreference='Stop';$env:PYTHONUTF8='1';$d=$PSScriptRoot;$src="$d/../../V02/P06_Color_V02.blend";if($args[0] -eq 'render' -or $args[0] -eq 'check'){$src="$d/../P06_Color_V06.blend"};$log="$d/$($args[0]).log";& 'D:/Software/Blender Foundation/Blender 5.0/blender.exe' -b --factory-startup --disable-autoexec -t 12 $src --python-exit-code 1 --python "$d/cmf.py" -- @args *> $log;gc $log -Tail 16;exit $LASTEXITCODE




