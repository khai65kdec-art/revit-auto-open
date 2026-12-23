# Builds Install-RevitAutoOpen.exe from Setup.cs and RevitAutoOpen.extension. Needs PowerShell 7.
# Usage: pwsh installer/build.ps1 [-Out <exe>] [-RefDir <.NET Framework 4.x reference folder>]
param(
    [string]$Out = "Install-RevitAutoOpen.exe",
    [string]$RefDir = "$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319"
)
$ErrorActionPreference = "Stop"
$Out = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Out)
$ext = Join-Path (Split-Path $PSScriptRoot) "RevitAutoOpen.extension"
$version = [regex]::Match((Get-Content -Raw "$ext/lib/autoopen/__init__.py"), '(?m)^VERSION = "([0-9.]+)"').Groups[1].Value
if (-not $version) { throw "VERSION not found" }

# Payload: the extension, without Python cache files
$payload = [IO.MemoryStream]::new()
$zip = [IO.Compression.ZipArchive]::new($payload, "Create", $true)
Get-ChildItem $ext -Recurse -File | Where-Object { $_.FullName -notmatch '__pycache__|\.pyc$' } | Sort-Object FullName | ForEach-Object {
    $w = $zip.CreateEntry([IO.Path]::GetRelativePath($ext, $_.FullName).Replace('\', '/')).Open()
    $bytes = [IO.File]::ReadAllBytes($_.FullName)
    $w.Write($bytes, 0, $bytes.Length); $w.Dispose()
}
$zip.Dispose()

Add-Type -Path "$PSHOME/Microsoft.CodeAnalysis.CSharp.dll"
$cs = [Microsoft.CodeAnalysis.CSharp.CSharpSyntaxTree]
$four = ($version.Split('.') + '0', '0', '0')[0..3] -join '.'
$trees = [Microsoft.CodeAnalysis.SyntaxTree[]]@(
    $cs::ParseText([IO.File]::ReadAllText("$PSScriptRoot/Setup.cs")),
    $cs::ParseText("[assembly: System.Reflection.AssemblyVersion(`"$four`")] [assembly: System.Reflection.AssemblyFileVersion(`"$four`")]"))
$refs = [Microsoft.CodeAnalysis.MetadataReference[]]@("mscorlib", "System", "System.Core", "System.Drawing", "System.Windows.Forms", "System.IO.Compression" |
    ForEach-Object { [Microsoft.CodeAnalysis.MetadataReference]::CreateFromFile("$RefDir/$_.dll") })
$options = [Microsoft.CodeAnalysis.CSharp.CSharpCompilationOptions]::new([Microsoft.CodeAnalysis.OutputKind]::WindowsApplication).
    WithOptimizationLevel([Microsoft.CodeAnalysis.OptimizationLevel]::Release)
$comp = [Microsoft.CodeAnalysis.CSharp.CSharpCompilation]::Create("Install-RevitAutoOpen", $trees, $refs, $options)

$ico = [IO.File]::OpenRead("$PSScriptRoot/icon.ico")
$man = [IO.File]::OpenRead("$PSScriptRoot/app.manifest")
$res = $comp.CreateDefaultWin32Resources($true, $false, $man, $ico)
$data = $payload.ToArray()
$embed = [Microsoft.CodeAnalysis.ResourceDescription]::new("payload.zip", [Func[IO.Stream]] { [IO.MemoryStream]::new($data) }.GetNewClosure(), $true)
$pe = [IO.MemoryStream]::new()
$r = $comp.Emit($pe, $null, $null, $res, [Microsoft.CodeAnalysis.ResourceDescription[]]@($embed))
$ico.Dispose(); $man.Dispose()
if (-not $r.Success) { $r.Diagnostics | ForEach-Object { "$_" }; throw "Build failed" }
[IO.File]::WriteAllBytes($Out, $pe.ToArray())
"Built $Out (v$version, $([math]::Round($pe.Length / 1KB)) KB)"
