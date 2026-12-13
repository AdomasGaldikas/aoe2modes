param([string]$OutputDirectory)

$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$dist = Join-Path $repo 'dist'
if (-not $OutputDirectory) { $OutputDirectory = Join-Path $dist 'windows-setup' }
$compiler = Join-Path $env:WINDIR 'Microsoft.NET\Framework64\v4.0.30319\csc.exe'
if (-not (Test-Path -LiteralPath $compiler)) {
    $compiler = Join-Path $env:WINDIR 'Microsoft.NET\Framework\v4.0.30319\csc.exe'
}
$ram = Join-Path $dist 'ram-mod\RAM-v0.14.1-mixed-content.zip'
$speed = Join-Path $dist 'CBA Hero 4v4 RA Speed v0.3.1.aoe2scenario'
function Confirm-Payload([string]$Path, [string]$Hash) {
    if ((Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash -ne $Hash) {
        throw "The payload differs from the expected release: $Path"
    }
}
Confirm-Payload $ram 'a9a345754066b57b202ef13dc449b725502bcec1d2507af29a5e1d86a6edc6b8'
Confirm-Payload $speed 'd1b24e446e40cab26e931494576792e5ddba83d876d865b02ec3a5fd8fa06a5c'
$output = [IO.Directory]::CreateDirectory($ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($OutputDirectory)).FullName
$exe = Join-Path $output 'CBA-RAM-0.14.1-and-RA-Speed-0.3.1-Setup.exe'
$arguments = @(
    '/nologo', '/target:winexe', '/platform:anycpu', '/optimize+', '/warnaserror+',
    '/reference:System.Windows.Forms.dll', '/reference:System.Drawing.dll', '/reference:System.IO.Compression.dll',
    "/out:$exe", "/win32manifest:$PSScriptRoot\setup.manifest", "/resource:$ram,ram.zip", "/resource:$speed,speed.aoe2scenario",
    "$PSScriptRoot\Installer.cs", "$PSScriptRoot\Program.cs", "$PSScriptRoot\SetupWindow.cs"
)
& $compiler @arguments
if ($LASTEXITCODE -ne 0) { throw "C# compiler failed ($LASTEXITCODE)." }
Get-Item -LiteralPath $exe
