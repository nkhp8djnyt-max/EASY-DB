$ErrorActionPreference = "Stop"

Write-Host "Installing EasyDBMS Windows build dependencies..."

$pyLauncher = Get-Command py -ErrorAction SilentlyContinue
$python312 = $null

if ($pyLauncher) {
    & py -3.12 -c "import sys; raise SystemExit(0 if sys.version_info[:2] == (3, 12) else 1)" 2>$null
    if ($LASTEXITCODE -eq 0) {
        $python312 = @($pyLauncher.Source, "-3.12")
    }
}

if (-not $python312) {
    $python = Get-Command python -ErrorAction SilentlyContinue
    if ($python) {
        & python -c "import sys; raise SystemExit(0 if sys.version_info[:2] == (3, 12) else 1)" 2>$null
        if ($LASTEXITCODE -eq 0) {
            $python312 = @($python.Source)
        }
    }
}

if (-not $python312) {
    if (Get-Command winget -ErrorAction SilentlyContinue) {
        winget install --exact --id Python.Python.3.12 --accept-package-agreements --accept-source-agreements
    }
    else {
        throw "Python 3.12 is required. Install it with: winget install --exact --id Python.Python.3.12"
    }

    $pyLauncher = Get-Command py -ErrorAction SilentlyContinue
    if (-not $pyLauncher) {
        throw "Python 3.12 was installed but py.exe is unavailable. Restart VS Code and run this task again."
    }
    $python312 = @($pyLauncher.Source, "-3.12")
}

function Invoke-Python312 {
    param([Parameter(ValueFromRemainingArguments = $true)][string[]]$Arguments)
    if ($python312.Length -eq 1) {
        & $python312[0] @Arguments
    }
    else {
        & $python312[0] $python312[1] @Arguments
    }
}

Invoke-Python312 -m pip install --upgrade pip
Invoke-Python312 -m pip install -e ".[gui,cloud,build]"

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

if (Get-Command choco -ErrorAction SilentlyContinue) {
    choco install vcredist140 --no-progress -y
}
elseif (Get-Command winget -ErrorAction SilentlyContinue) {
    winget install --exact --id Microsoft.VCRedist.2015+.x64 --accept-package-agreements --accept-source-agreements
}

Write-Host "Build dependencies are ready."
