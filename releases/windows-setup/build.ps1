param([string]$OutputDirectory)

$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$dist = Join-Path $repo 'dist'
if (-not $OutputDirectory) { $OutputDirectory = Join-Path $dist 'windows-setup' }
$compiler = Join-Path $env:WINDIR 'Microsoft.NET\Framework64\v4.0.30319\csc.exe'
if (-not (Test-Path -LiteralPath $compiler)) {
    $compiler = Join-Path $env:WINDIR 'Microsoft.NET\Framework\v4.0.30319\csc.exe'
}
$ram = Join-Path $dist 'ram-mod\RAM-v0.14.5-mixed-content.zip'
$speed = Join-Path $dist 'CBA Hero 4v4 RA Speed v0.3.5.aoe2scenario'
function Confirm-Payload([string]$Path, [string]$Hash) {
    if ((Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash -ne $Hash) {
        throw "The payload differs from the expected release: $Path"
    }
}
Confirm-Payload $ram '302e91b8b3aeb970cabd49b14f4c498c378b18bd275b3000de34d5d952cadf57'
Confirm-Payload $speed '38d33b1e4c66275dc70493c285ca3825d9fdc0f5c5bce6292409ca2887eb8bc5'
$output = [IO.Directory]::CreateDirectory($ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($OutputDirectory)).FullName
$exe = Join-Path $output 'CBA-RAM-0.14.5-and-RA-Speed-0.3.5-Setup.exe'
$arguments = @(
    '/nologo', '/target:winexe', '/platform:anycpu', '/optimize+', '/warnaserror+',
    '/reference:System.Windows.Forms.dll', '/reference:System.Drawing.dll', '/reference:System.IO.Compression.dll',
    "/out:$exe", "/win32manifest:$PSScriptRoot\setup.manifest", "/resource:$ram,ram.zip", "/resource:$speed,speed.aoe2scenario",
    "$PSScriptRoot\Installer.cs", "$PSScriptRoot\Program.cs", "$PSScriptRoot\SetupWindow.cs"
)
& $compiler @arguments
if ($LASTEXITCODE -ne 0) { throw "C# compiler failed ($LASTEXITCODE)." }
Get-Item -LiteralPath $exe
