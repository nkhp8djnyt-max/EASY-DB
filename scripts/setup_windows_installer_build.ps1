$ErrorActionPreference = "Stop"

Write-Host "Installing EasyDBMS Windows build dependencies..."
python -m pip install --upgrade pip
python -m pip install -e ".[gui,cloud,build]"

$heat = Get-Command heat.exe -ErrorAction SilentlyContinue
$candle = Get-Command candle.exe -ErrorAction SilentlyContinue
$light = Get-Command light.exe -ErrorAction SilentlyContinue

if (-not $heat -or -not $candle -or -not $light) {
    if (Get-Command choco -ErrorAction SilentlyContinue) {
        choco install wixtoolset --no-progress -y
    }
    elseif (Get-Command winget -ErrorAction SilentlyContinue) {
        winget install --exact --id WiXToolset.WixToolset --accept-package-agreements --accept-source-agreements
    }
    else {
        throw "Install WiX Toolset 3.14 first: https://wixtoolset.org/releases/"
    }
}

Write-Host "Build dependencies are ready."
