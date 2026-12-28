$ErrorActionPreference='Stop'; $env:PYTHONUTF8='1'; $env:BLENDERMCP_NO_UPDATE_CHECK='1';$d=$PSScriptRoot; $src="$d/../../V02/P05_Finish_V02.blend"; if ($args[0] -in 'final','verify') {$src="$d/../P05_Finish_V03.blend"}; $log="$d/$($args[0]).log"; & 'D:/Software/Blender Foundation/Blender 5.0/blender.exe' -b --factory-startup --disable-autoexec -t 14 $src --python-exit-code 1 --python "$d/study.py" -- @args *> $log; gc $log -Tail 90; exit $LASTEXITCODE


