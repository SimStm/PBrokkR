# Adds the PBrokkR folder (the one holding this script, pbrokkr.exe and pbrokkr-cli.exe) to the user's PATH, so
# `pbrokkr-cli` works in any new terminal. No administrator rights: only the current user's PATH changes.
#   add-to-path.cmd            add (double-click works)
#   remove-from-path.cmd       remove it again
# Moved the folder? Run remove-from-path in the old place (or just run add-to-path again in the new one).
param([switch]$Remove)
$ErrorActionPreference = "Stop"

$dir = (Resolve-Path $PSScriptRoot).Path.TrimEnd("\")
if (-not $Remove -and -not (Test-Path (Join-Path $dir "pbrokkr-cli.exe"))) {
    Write-Host "pbrokkr-cli.exe is not next to this script: run it from the PBrokkR folder." -ForegroundColor Red
    exit 1
}

# read the raw value (keeps %VARIABLES% unexpanded) and write it back as an expandable string
$keyName = if ($env:PBROKKR_PATH_KEY) { $env:PBROKKR_PATH_KEY } else { "Environment" }  # tests use a scratch key
$key = [Microsoft.Win32.Registry]::CurrentUser.CreateSubKey($keyName)
$raw = [string]$key.GetValue("Path", "", [Microsoft.Win32.RegistryValueOptions]::DoNotExpandEnvironmentNames)
$parts = @($raw -split ";" | Where-Object { $_ -ne "" })
$mine = { param($p) [Environment]::ExpandEnvironmentVariables($p).TrimEnd("\") -ieq $dir }
$others = @($parts | Where-Object { -not (& $mine $_) })

if ($Remove) {
    if ($others.Count -eq $parts.Count) { Write-Host "PBrokkR was not on your PATH: nothing to do."; exit 0 }
    $key.SetValue("Path", ($others -join ";"), [Microsoft.Win32.RegistryValueKind]::ExpandString)
    $done = "Removed from your PATH: $dir"
} else {
    if ($others.Count -ne $parts.Count) { Write-Host "Already on your PATH: $dir"; exit 0 }
    $key.SetValue("Path", (($parts + $dir) -join ";"), [Microsoft.Win32.RegistryValueKind]::ExpandString)
    $done = "Added to your PATH: $dir"
}
$key.Close()

# tell Explorer and new terminals that the environment changed (otherwise only after signing out)
if ($keyName -eq "Environment") {
Add-Type -Namespace PBrokkR -Name Env -MemberDefinition @"
[DllImport("user32.dll", SetLastError = true, CharSet = CharSet.Auto)]
public static extern IntPtr SendMessageTimeout(IntPtr hWnd, uint Msg, UIntPtr wParam, string lParam, uint fuFlags,
                                               uint uTimeout, out UIntPtr lpdwResult);
"@
$result = [UIntPtr]::Zero
[void][PBrokkR.Env]::SendMessageTimeout([IntPtr]0xffff, 0x1A, [UIntPtr]::Zero, "Environment", 2, 5000, [ref]$result)
}

Write-Host $done -ForegroundColor Green
if (-not $Remove) { Write-Host "Open a NEW terminal and try:  pbrokkr-cli --version" }
