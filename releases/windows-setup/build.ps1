param([string]$OutputDirectory)

$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$dist = Join-Path $repo 'dist'
if (-not $OutputDirectory) { $OutputDirectory = Join-Path $dist 'windows-setup' }
$compiler = Join-Path $env:WINDIR 'Microsoft.NET\Framework64\v4.0.30319\csc.exe'
if (-not (Test-Path -LiteralPath $compiler)) {
    $compiler = Join-Path $env:WINDIR 'Microsoft.NET\Framework\v4.0.30319\csc.exe'
}
$ram = Join-Path $dist 'ram-mod\RAM-v0.14.2-mixed-content.zip'
$speed = Join-Path $dist 'CBA Hero 4v4 RA Speed v0.3.2.aoe2scenario'
function Confirm-Payload([string]$Path, [string]$Hash) {
    if ((Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash -ne $Hash) {
        throw "The payload differs from the expected release: $Path"
    }
}
Confirm-Payload $ram '23e358ef456acfd986664ffa403f87e492157396d9c626e0e65f1071f83df889'
Confirm-Payload $speed '8a7c4562dd4fba56398fded15ae4b9f03985650dea242c8b1e1099c4e9e86caa'
$output = [IO.Directory]::CreateDirectory($ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($OutputDirectory)).FullName
$exe = Join-Path $output 'CBA-RAM-0.14.2-and-RA-Speed-0.3.2-Setup.exe'
$arguments = @(
    '/nologo', '/target:winexe', '/platform:anycpu', '/optimize+', '/warnaserror+',
    '/reference:System.Windows.Forms.dll', '/reference:System.Drawing.dll', '/reference:System.IO.Compression.dll',
    "/out:$exe", "/win32manifest:$PSScriptRoot\setup.manifest", "/resource:$ram,ram.zip", "/resource:$speed,speed.aoe2scenario",
    "$PSScriptRoot\Installer.cs", "$PSScriptRoot\Program.cs", "$PSScriptRoot\SetupWindow.cs"
)
& $compiler @arguments
if ($LASTEXITCODE -ne 0) { throw "C# compiler failed ($LASTEXITCODE)." }
Get-Item -LiteralPath $exe
