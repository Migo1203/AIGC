$ErrorActionPreference='Stop';$D=$PSScriptRoot;$P=Split-Path $D;$root=Split-Path (Split-Path $P);$src=Join-Path $P '..\V03.1\P04_Stand_V03.1.blend';$env:PYTHONUTF8='1';$env:BLENDERMCP_NO_UPDATE_CHECK='1';$exe='D:\Software\Blender Foundation\Blender 5.0\blender.exe';$mode=$args[0];$log="$D\$mode.log";if($mode -in 'verify','render','validate'){$src="$P\P04_Stand_V04.blend"}; & $exe -b --factory-startup -t 16 --disable-autoexec $src --python-exit-code 1 --python "$D\poses.py" -- @args *> $log;Get-Content $log -Tail 23;exit $LASTEXITCODE




