param([string]$OutputDirectory)

$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$dist = Join-Path $repo 'dist'
if (-not $OutputDirectory) { $OutputDirectory = Join-Path $dist 'windows-setup' }
$compiler = Join-Path $env:WINDIR 'Microsoft.NET\Framework64\v4.0.30319\csc.exe'
if (-not (Test-Path -LiteralPath $compiler)) {
    $compiler = Join-Path $env:WINDIR 'Microsoft.NET\Framework\v4.0.30319\csc.exe'
}
$ram = Join-Path $dist 'ram-mod\RAM-v0.14.6-mixed-content.zip'
$speed = Join-Path $dist 'CBA Hero 4v4 RA Speed v0.3.6.aoe2scenario'
function Confirm-Payload([string]$Path, [string]$Hash) {
    if ((Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash -ne $Hash) {
        throw "The payload differs from the expected release: $Path"
    }
}
Confirm-Payload $ram '0fdf46173bf523b4147ce0380dfa19775b7d791f038ba6a0f1acb0c3437c2b1a'
Confirm-Payload $speed '54d5918093457dce2e6611f276352d07a6474a0ac1940a8f9e9d111efcbddb1e'
$output = [IO.Directory]::CreateDirectory($ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($OutputDirectory)).FullName
$exe = Join-Path $output 'CBA-RAM-0.14.6-and-RA-Speed-0.3.6-Setup.exe'
$arguments = @(
    '/nologo', '/target:winexe', '/platform:anycpu', '/optimize+', '/warnaserror+',
    '/reference:System.Windows.Forms.dll', '/reference:System.Drawing.dll', '/reference:System.IO.Compression.dll',
    "/out:$exe", "/win32manifest:$PSScriptRoot\setup.manifest", "/resource:$ram,ram.zip", "/resource:$speed,speed.aoe2scenario",
    "$PSScriptRoot\Installer.cs", "$PSScriptRoot\Program.cs", "$PSScriptRoot\SetupWindow.cs"
)
& $compiler @arguments
if ($LASTEXITCODE -ne 0) { throw "C# compiler failed ($LASTEXITCODE)." }
Get-Item -LiteralPath $exe
