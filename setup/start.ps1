param([switch]$InstallOnly,[switch]$OpenCode,[string]$Target='aspirin')
$ErrorActionPreference='Stop'
if (![Environment]::Is64BitOperatingSystem -or $env:PROCESSOR_ARCHITECTURE -notin 'AMD64','x86') {throw 'Windows x64 is required.'}
Set-Location (Split-Path $PSScriptRoot)
$base=if($env:ASPIRIN_HOME){[IO.Path]::GetFullPath($env:ASPIRIN_HOME)}else{Join-Path $env:LOCALAPPDATA 'AspirinLab\v1'}
New-Item -ItemType Directory -Force -Path $base | Out-Null
$uv=Join-Path $base 'uv.exe'
$env:UV_PYTHON_INSTALL_DIR=Join-Path $base 'python'
$env:UV_HTTP_TIMEOUT='900'
$env:UV_CONCURRENT_DOWNLOADS='4'
$env:UV_INDEX_URL='https://pypi.org/simple'
$env:UV_LINK_MODE='copy'
$env:PYTHONUTF8='1'
$env:PYTHONNOUSERSITE='1'
$env:PYTHONPATH=''
$env:PYTHONHOME=''
$env:ASPIRIN_HOME=$base
if(!(Test-Path $uv)){
    $zip=Join-Path $base 'uv.zip'
    $url='https://files.pythonhosted.org/packages/38/82/94f08992eeb193dc3d5baac437d1867cd37f040f34c7b1a4b1bde2bc4b4b/uv-0.8.22-py3-none-win_amd64.whl'
    if(!(Test-Path $zip) -or (Get-FileHash $zip).Hash -ne 'cda349c9ea53644d8d9ceae30db71616b733eb5330375ab4259765aef494b74e'){
    curl.exe -fSL --retry 4 --proto '=https' --proto-redir '=https' -o $zip $url
    if($LASTEXITCODE -ne 0){throw 'uv download failed'}
    }
    if((Get-FileHash $zip).Hash -ne 'cda349c9ea53644d8d9ceae30db71616b733eb5330375ab4259765aef494b74e'){throw 'uv download integrity failure'}
    tar.exe -xf $zip -C $base uv-0.8.22.data/scripts/uv.exe
    if($LASTEXITCODE -ne 0){throw 'Cannot extract uv'}
    Copy-Item -LiteralPath (Join-Path $base 'uv-0.8.22.data/scripts/uv.exe') -Destination $uv
}
foreach($v in '3.12.11','3.8.20'){
    if(!(Test-Path "$base\python\cpython-$v-windows-x86_64-none\python.exe")){
        & $uv python install --no-bin $v
        if($LASTEXITCODE -ne 0){throw "Cannot install Python $v"}
    }
}
$action=if($InstallOnly){'install'}elseif($OpenCode){'chat'}else{'run'}
& "$base\python\cpython-3.12.11-windows-x86_64-none\python.exe" -I -u "$PSScriptRoot\install.py" $action $Target
exit $LASTEXITCODE
