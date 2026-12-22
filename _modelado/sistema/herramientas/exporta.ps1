# Exporta personajes a CAST en segundo plano, varios a la vez, sin tocar el Blender abierto ni guardar personajes.blend.
# Solo instala los que pasan las comprobaciones. Lee la version GUARDADA de personajes.blend, las fichas y las tomas.
[CmdletBinding(PositionalBinding = $false)]
param([switch]$Completo, [int]$AlaVez = 2, [Parameter(Position = 0, ValueFromRemainingArguments = $true)][string[]]$Nombres)
$ErrorActionPreference = 'Stop'
$sis = Split-Path $PSScriptRoot; $raiz = Split-Path (Split-Path $sis); $mod = Join-Path $raiz 'cast\modelos'
$exe = $env:BLENDER
if (-not $exe) { $exe = Get-ChildItem "$env:ProgramFiles\Blender Foundation\Blender *\blender.exe" -ErrorAction SilentlyContinue | Sort-Object { [version]($_.Directory.Name -replace '[^\d.]', '') } | Select-Object -Last 1 -ExpandProperty FullName }
if (-not $exe) { Write-Host 'No encuentro Blender. Indica la ruta: set BLENDER=C:\...\blender.exe'; exit 1 }
$hay = Get-ChildItem "$sis\fichas\*.json" | Where-Object { -not (Get-Content $_.FullName -Raw -Encoding UTF8 | ConvertFrom-Json).poses } | ForEach-Object BaseName
if (-not $Nombres) { $Nombres = $hay }
$no = $Nombres | Where-Object { $hay -notcontains $_ }
if ($no) { Write-Host "No hay ficha de: $($no -join ', '). Hay: $($hay -join ', ')"; exit 1 }
$tmp = Join-Path $env:TEMP ('cast_exporta_' + (Get-Date -Format 'yyyyMMdd_HHmmss')); New-Item -ItemType Directory "$tmp\modelos" | Out-Null
Copy-Item "$raiz\personajes.blend" $tmp; Copy-Item $sis "$tmp\sistema" -Recurse
$env:CAST_HILOS = [Math]::Max(1, [int]([Environment]::ProcessorCount / 2 / $AlaVez))
Write-Host "Exportando $($Nombres.Count) personaje(s), $AlaVez a la vez. Puedes seguir trabajando en Blender."
$cola = [Collections.Queue]@($Nombres); $van = @(); $mal = @()
while ($cola.Count -or $van.Count) {
  while ($cola.Count -and $van.Count -lt $AlaVez) {
    $n = $cola.Dequeue()
    $a = "--factory-startup -b `"$tmp\personajes.blend`" --python-exit-code 3 --python `"$tmp\sistema\herramientas\exporta.py`" -- `"$tmp\sistema`" `"$tmp\modelos\$n`" $n $([int][bool]$Completo)"
    $p = Start-Process $exe $a -PassThru -WindowStyle Hidden -RedirectStandardOutput "$tmp\$n.txt" -RedirectStandardError "$tmp\$n.err.txt"; $null = $p.Handle; try { $p.PriorityClass = 'BelowNormal' } catch { }; $van += @{ n = $n; p = $p }
  }
  Start-Sleep -Milliseconds 500
  foreach ($v in @($van | Where-Object { $_.p.HasExited })) {
    $van = @($van | Where-Object { $_ -ne $v }); $n = $v.n; $o = "$tmp\modelos\$n"
    $l = Get-Content "$tmp\$n.txt", "$tmp\$n.err.txt" -Encoding UTF8 | Where-Object { $_ -match '^(HECHO|MAL|\w*Error:)|^  - ' }
    $l = $l | ForEach-Object { if ($_ -like 'MAL *') { $_.Substring(4) | ConvertFrom-Json | ConvertTo-Json -Compress -Depth 9 } else { $_ } }
    if ($v.p.ExitCode -eq 0 -and (Test-Path "$o\$n.glb") -and (Test-Path "$o\$n.json")) {
      New-Item -ItemType Directory "$mod\voz" -Force | Out-Null
      if (Test-Path "$o\voz") { Copy-Item "$o\voz\*" "$mod\voz" -Force }
      Copy-Item "$o\$n.glb" $mod -Force; Copy-Item "$o\$n.json" $mod -Force      # el .json, al final: es el que avisa al visor
      $i = "$mod\indice.json"; $ind = @(); if (Test-Path $i) { $ind = @(Get-Content $i -Raw | ConvertFrom-Json | ForEach-Object { $_ }) }
      if ($ind -notcontains $n) { [IO.File]::WriteAllText($i, '["' + ((@($ind) + $n) -join '", "') + '"]') }
      Write-Host "  $n  $($l -join ' ')"
    } else { $mal += $n; Write-Host "  $n  NO INSTALADO: $($l -join ' ')" }
  }
}
if ($mal) { Write-Host "Sin instalar: $($mal -join ', '). En CAST sigue su version anterior. Detalles en $tmp"; exit 2 }
Remove-Item $tmp -Recurse -Force; Write-Host 'Todo en CAST.'
