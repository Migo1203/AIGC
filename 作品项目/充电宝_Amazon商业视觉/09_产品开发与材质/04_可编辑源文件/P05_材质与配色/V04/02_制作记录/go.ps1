$ErrorActionPreference='Stop'; $env:PYTHONUTF8='1'; $env:BLENDERMCP_NO_UPDATE_CHECK='1';$d=$PSScriptRoot; $src="$d/../../V02/P05_Finish_V02.blend"; if ($args[0] -in 'final','verify','cpu') {$src="$d/../P05_Finish_V04.blend"}; $log="$d/$($args[0]).log"; & 'D:/Software/Blender Foundation/Blender 5.0/blender.exe' -b --factory-startup --disable-autoexec --log-level 2 --log render -t 12 $src --python-exit-code 1 --python "$d/combine.py" -- @args *> $log; gc $log -Tail 90; exit $LASTEXITCODE




