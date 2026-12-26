#Requires -Version 5.1
<#
.SYNOPSIS
    Run every Windows installer with -WhatIf and check that it changes nothing.
.DESCRIPTION
    Each script runs in its own process with a temporary profile that holds a sample
    Notepad++ config.xml. It has to describe the change, exit cleanly and leave the
    profile, the Windows color settings and the saved ISE settings as they were.
    Scripts also run in PowerShell 7 when it is installed, except the ISE installers,
    which only support Windows PowerShell 5.1.

    The Notepad++ installers then run for real, because the temporary profile holds
    everything they write. The Windows and ISE installers never do.

    The commands under "Removing the theme" in the Notepad++ and Windows guides run in
    the same profile. They have to delete the files the installers copy and nothing else.

    The profile has square brackets in its name. A command without -LiteralPath takes them
    for a pattern, which matches the profile next to it. No installer or guide may use one.
.PARAMETER App
    Check only this folder under apps/, for example notepad-plus-plus.
.EXAMPLE
    powershell -ExecutionPolicy Bypass -File tools/test-installers.ps1
#>
[CmdletBinding()]
param([string]$App = '*')

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$Apps = Join-Path (Split-Path -Parent $PSScriptRoot) 'apps'
$Installers = @(Get-ChildItem -LiteralPath $Apps -Recurse -File -Filter '*.ps1' |
    Where-Object { $_.Name -match '^(install|apply)-' -and $_.Directory.Name -like $App } | Sort-Object FullName)
if ($Installers.Count -eq 0) {
    throw "No installers found in $(Join-Path $Apps $App)"
}

$Shells = @('powershell.exe', 'pwsh.exe') | Where-Object { Get-Command $_ -ErrorAction SilentlyContinue }
# These settings can't be moved to the temporary profile, so they are only read and compared.
$SettingsKeys = @(
    'HKCU:\Software\Microsoft\Windows\CurrentVersion\Themes\Personalize',
    'HKCU:\Software\Microsoft\Windows\DWM',
    'HKCU:\Software\Microsoft\Windows\CurrentVersion\Explorer\Accent',
    'HKCU:\Control Panel\Desktop',
    'HKCU:\Control Panel\Colors',
    'HKCU:\Software\Microsoft\PowerShell\3\Hosts\PowerShellISE\ColorThemes'
)
$IseSettings = Join-Path ([Environment]::GetFolderPath('LocalApplicationData')) 'Microsoft_Corporation'
$HasIse = $true
try { Add-Type -AssemblyName Microsoft.PowerShell.GPowerShell } catch { $HasIse = $false }

$TempRoot = Join-Path ([System.IO.Path]::GetTempPath()) ('rfs themes ' + [guid]::NewGuid().ToString('N'))
$TempProfile = Join-Path $TempRoot 'visitor [a]'
$OtherProfile = Join-Path $TempRoot 'visitor a'
$NppDir = Join-Path $TempProfile 'Roaming\Notepad++'

function Get-State {
    $folders = @($TempRoot, $IseSettings) | Where-Object { Test-Path -LiteralPath $_ }
    Get-ChildItem -LiteralPath $folders -Recurse -Force | Sort-Object FullName | ForEach-Object {
        if ($_.PSIsContainer) { $_.FullName } else { "$($_.FullName) $((Get-FileHash -LiteralPath $_.FullName).Hash)" }
    }
    foreach ($key in $SettingsKeys) {
        if (Test-Path -LiteralPath $key) {
            $item = Get-Item -LiteralPath $key
            foreach ($name in ($item.GetValueNames() | Sort-Object)) {
                "$key $name = $($item.GetValue($name) -join ',')"
            }
        }
    }
}

function Write-File([string]$Path, [string]$Text) {
    New-Item -ItemType Directory -Path (Split-Path -Parent $Path) -Force | Out-Null
    [System.IO.File]::WriteAllText($Path, $Text)
}

function Get-Other {
    (Get-ChildItem -LiteralPath $OtherProfile -Recurse -File | Sort-Object FullName |
        ForEach-Object { "$($_.FullName) $([System.IO.File]::ReadAllText($_.FullName))" }) -join "`n"
}

$Saved = @{ APPDATA = $env:APPDATA; LOCALAPPDATA = $env:LOCALAPPDATA }
$Failed = 0
$Guides = @(Get-ChildItem -LiteralPath $Apps -Recurse -File -Filter 'README.md' | Where-Object { $_.Directory.Name -like $App })
foreach ($hit in Select-String -LiteralPath ($Installers + $Guides).FullName -Pattern '\b(Test-Path|(Copy|Move|Rename|Remove|Get)-Item|Get-ChildItem|(Get|Set|Add|Clear)-Content)\b(?! -LiteralPath)') {
    $Failed++
    Write-Host "[x] $(Split-Path -Leaf (Split-Path -Parent $hit.Path))/$($hit.Filename):$($hit.LineNumber) needs -LiteralPath: $($hit.Line.Trim())"
}
try {
    New-Item -ItemType Directory -Path $NppDir, (Join-Path $TempProfile 'Local') -Force | Out-Null
    $Config = Join-Path $NppDir 'config.xml'
    $Sample = '<?xml version="1.0" encoding="UTF-8" ?><NotepadPlus><GUIConfigs /></NotepadPlus>'
    [System.IO.File]::WriteAllText($Config, $Sample)
    foreach ($file in 'config.xml', 'config.xml.pre-rfs.bak') { Write-File (Join-Path $OtherProfile "Roaming\Notepad++\$file") 'other' }
    $other = Get-Other
    $env:APPDATA = Join-Path $TempProfile 'Roaming'
    $env:LOCALAPPDATA = Join-Path $TempProfile 'Local'

    foreach ($script in $Installers) {
        $isIse = $script.Directory.Name -eq 'powershell-ise'
        foreach ($shell in $Shells) {
            $label = "$($script.Directory.Name)/$($script.Name) ($shell)"
            if ($isIse -and $shell -ne 'powershell.exe') { continue }
            if ($isIse -and -not $HasIse) {
                Write-Host "[skip] $label needs PowerShell ISE, which this computer does not have"
                continue
            }
            $before = @(Get-State) -join "`n"
            # A child's error text must not stop this script before the result is reported.
            $ErrorActionPreference = 'Continue'
            $output = (& $shell -NoProfile -ExecutionPolicy Bypass -File $script.FullName -WhatIf 2>&1 | Out-String).Trim()
            $code = $LASTEXITCODE
            $ErrorActionPreference = 'Stop'

            $problem = if ($code -ne 0) { "exited with $code" }
                elseif ($output -notmatch 'What if:') { 'did not describe the change' }
                elseif ((@(Get-State) -join "`n") -ne $before) { 'changed files or settings' }
            if ($problem) {
                $Failed++
                Write-Host "[x] $label $problem`n$output"
            } else {
                Write-Host "[ok] $label"
            }
        }
    }

    foreach ($script in ($Installers | Where-Object { $_.Directory.Name -eq 'notepad-plus-plus' })) {
        foreach ($shell in $Shells) {
            $label = "$($script.Directory.Name)/$($script.Name) ($shell)"
            # Closing the window while the settings are being saved must leave the old file in place.
            $source = [System.IO.File]::ReadAllText($script.FullName)
            $cut = Join-Path $TempProfile 'interrupted.ps1'
            [System.IO.File]::WriteAllText($cut, $source.Replace('$Doc.Save($Writer)', 'Stop-Process -Id $PID -Force'))
            foreach ($case in @{ Name = 'saved'; File = $script.FullName }, @{ Name = 'interrupted'; File = $cut }) {
                Get-ChildItem -LiteralPath $NppDir | Remove-Item -Recurse -Force
                [System.IO.File]::WriteAllText($Config, $Sample)
                $ErrorActionPreference = 'Continue'
                $output = (& $shell -NoProfile -ExecutionPolicy Bypass -File $case.File 2>&1 | Out-String).Trim()
                $code = $LASTEXITCODE
                $ErrorActionPreference = 'Stop'

                $text = [System.IO.File]::ReadAllText($Config)
                $backup = Join-Path $NppDir 'config.xml.pre-rfs.bak'
                $problem = if (-not (Test-Path -LiteralPath $backup) -or [System.IO.File]::ReadAllText($backup) -cne $Sample) { 'did not keep a backup' }
                    elseif ($case.Name -eq 'interrupted') {
                        if ($code -eq 0) { 'was not interrupted, so check this test' }
                        elseif ($text -cne $Sample) { "left a damaged config.xml of $($text.Length) characters" }
                    }
                    elseif ($code -ne 0) { "exited with $code" }
                    elseif (-not ([xml]$text).SelectSingleNode("/NotepadPlus/GUIConfigs/GUIConfig[@name='DarkMode']")) { 'did not apply the theme' }
                    elseif (Test-Path -LiteralPath "$Config.tmp") { 'left a temporary file behind' }
                if (-not $problem -and (Get-Other) -cne $other) { $problem = 'changed another profile' }
                if ($problem) {
                    $Failed++
                    Write-Host "[x] $label $($case.Name): $problem`n$output"
                } else {
                    Write-Host "[ok] $label $($case.Name)"
                }
            }
        }
    }
    foreach ($name in ('notepad-plus-plus', 'windows' | Where-Object { $_ -like $App })) {
        $source = Join-Path $Apps $name
        $guide = [System.IO.File]::ReadAllText((Join-Path $source 'README.md'))
        $section = [regex]::Match($guide, '(?s)### Removing the theme\n(.*?)\n## ').Groups[1].Value
        $steps = @([regex]::Matches($section, '(?s)```powershell\n(.*?)```') | ForEach-Object { $_.Groups[1].Value })
        # Everything the installers copy, files of the visitor's own that look like it, and the order of the steps.
        # The backup goes in the last one. In Windows that one runs twice, which must not print errors.
        if ($name -eq 'windows') {
            $folder, $backup, $kept, $order = 'Local', 'rfs-themes\windows\backup-pre-rfs.reg', @(), @(0, 1, 1)
            $mine = 'Microsoft\Windows\Themes\Cyclorama Custom.theme', 'rfs-themes\windows\Cyclorama Custom.theme',
                'rfs-themes\windows\wallpapers\cyclorama-mine-4k.png'
            $copied = @(foreach ($file in Get-ChildItem -LiteralPath $source -Filter 'Cyclorama *.theme') {
                "Microsoft\Windows\Themes\$($file.Name)", "rfs-themes\windows\$($file.Name)"
            }) + @(foreach ($file in Get-ChildItem -LiteralPath (Join-Path $source 'wallpapers') -Filter 'cyclorama-*.png') {
                "rfs-themes\windows\wallpapers\$($file.Name)"
            })
        } else {
            $folder, $backup, $kept, $order = 'Roaming\Notepad++', 'config.xml.pre-rfs.bak', @('config.xml'), @(0)
            $mine = 'themes\Cyclorama Mine.xml', 'themes\Mine.xml'
            $copied = @(foreach ($file in Get-ChildItem -LiteralPath $source -Filter 'Cyclorama *.xml') { "themes\$($file.Name)" })
        }
        $root = Join-Path $TempProfile $folder
        foreach ($case in @{ Name = 'with files of your own'; Files = $mine }, @{ Name = 'without'; Files = @() }) {
            Get-ChildItem -LiteralPath $TempProfile, $OtherProfile | Remove-Item -Recurse -Force
            foreach ($file in $case.Files + $kept + $copied + $backup) {
                Write-File (Join-Path $root $file) $file
                Write-File (Join-Path (Join-Path $OtherProfile $folder) $file) 'other'
            }
            $other = Get-Other
            $problem = if ($copied.Count -lt 3) { 'has nothing to check' }
                elseif ($steps.Count -ne $order[-1] + 1) { "has $($steps.Count) step(s) instead of $($order[-1] + 1). The backup goes last" }
            foreach ($i in $order) {
                if ($problem) { break }
                $script = Join-Path $TempProfile 'remove.ps1'
                [System.IO.File]::WriteAllText($script, $steps[$i])
                $ErrorActionPreference = 'Continue'
                $output = (& powershell.exe -NoProfile -NonInteractive -ExecutionPolicy Bypass -File $script 2>&1 | Out-String).Trim()
                $ErrorActionPreference = 'Stop'
                # The last step deletes the backup or puts it back to where it came from.
                $expected = @($case.Files + $kept + $(if ($i -lt $order[-1]) { $backup }) | Where-Object { $_ } | Sort-Object)
                $left = @(Get-ChildItem -LiteralPath $root -Recurse -File | ForEach-Object { $_.FullName.Substring($root.Length + 1) } | Sort-Object)
                $problem = if ($output) { "printed an error in step $($i + 1): $output" }
                    elseif (($left -join ', ') -ne ($expected -join ', ')) { "left these files in step $($i + 1): $($left -join ', ')" }
                    elseif ((Get-Other) -cne $other) { "changed another profile in step $($i + 1)" }
            }
            if (-not $problem -and $name -eq 'windows' -and (Test-Path -LiteralPath (Join-Path $root 'rfs-themes')) -ne [bool]$case.Files) {
                $problem = 'has to remove its folders only when they are empty'
            }
            if (-not $problem -and $name -ne 'windows' -and [System.IO.File]::ReadAllText($Config) -ne $backup) { $problem = 'did not restore config.xml' }
            if ($problem) {
                $Failed++
                Write-Host "[x] $name/README.md removal $($case.Name): $problem"
            } else {
                Write-Host "[ok] $name/README.md removal $($case.Name)"
            }
        }
    }
} finally {
    $env:APPDATA = $Saved.APPDATA
    $env:LOCALAPPDATA = $Saved.LOCALAPPDATA
    Remove-Item -LiteralPath $TempRoot -Recurse -Force -ErrorAction SilentlyContinue
}

if ($Failed -gt 0) {
    Write-Host "[x] $Failed installer run(s) failed"
    exit 1
}
Write-Host "[ok] $($Installers.Count) installers previewed their changes and left everything as it was"
# The last installer was interrupted on purpose. Its exit code must not become the result of this check.
exit 0
