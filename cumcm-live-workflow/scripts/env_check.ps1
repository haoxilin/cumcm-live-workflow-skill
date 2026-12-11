#Requires -Version 5.1
<#
.SYNOPSIS
  数学建模竞赛 skill 环境自检：判定竞赛模式（国赛 CUMCM / 美赛 MCM-ICM），
  并探测本机引擎（MATLAB / Python）与工具链（LaTeX / PDF），给出推荐引擎。

.DESCRIPTION
  被 SKILL.md 的"启用协议"第 0 步调用。输出两段：
    1) 人类可读清单（可直接回显给用户）
    2) 机器可读 JSON（写入 <PROJECT_ROOT>/.mcm_env.json）

  判定规则：
    模式   = -Mode 指定 > 已有 .mcm_env.json 的 mode > 根目录 .competition 文件 > unset
    引擎   = matlab 可用 ? matlab : (python 可用 ? python : none)
    可用性 = 实际跑一次（matlab -batch / python import），不是查 PATH 就算过

.PARAMETER ProjectRoot
  题目/项目目录。JSON 落在这里。默认当前目录。

.PARAMETER Mode
  cumcm / mcm / auto（默认）。auto 时不猜，读已有标记；仍为空则记 unset，由对话里问一次。

.PARAMETER TimeoutSec
  MATLAB 探测超时，默认 90 s（首次启动可能 20–40 s）。
#>
param(
    [string]$ProjectRoot = (Get-Location).Path,
    [ValidateSet('auto', 'cumcm', 'mcm')]
    [string]$Mode = 'auto',
    [int]$TimeoutSec = 90
)

$ErrorActionPreference = 'Continue'
$result = [ordered]@{
    checked_at   = (Get-Date).ToString('s')
    project_root = $ProjectRoot
    mode         = 'unset'
    mode_source  = ''
    matlab       = [ordered]@{ available = $false; exe = ''; version = ''; error = '' }
    python       = [ordered]@{ available = $false; exe = ''; version = ''; packages = @{}; missing = @() }
    latex        = [ordered]@{ available = $false; xelatex = ''; latexmk = '' }
    pdf_tools    = [ordered]@{ available = $false; pdfinfo = ''; pdftotext = ''; pdffonts = ''; pdftoppm = '' }
    misc         = [ordered]@{ git = ''; node = '' }
    engine       = 'none'
    notes        = @()
}

# ------------------------------------------------------------------ 模式
if ($Mode -ne 'auto') {
    $result.mode = $Mode
    $result.mode_source = '命令行参数'
}
else {
    $envJson = Join-Path $ProjectRoot '.mcm_env.json'
    if (Test-Path $envJson) {
        try {
            $old = Get-Content $envJson -Raw | ConvertFrom-Json
            if ($old.mode -and $old.mode -ne 'unset') {
                $result.mode = $old.mode
                $result.mode_source = '已有 .mcm_env.json'
            }
        } catch { }
    }
    if ($result.mode -eq 'unset') {
        $marker = Join-Path $ProjectRoot '.competition'
        if (Test-Path $marker) {
            $m = (Get-Content $marker -Raw).Trim().ToLower()
            if ($m -in @('cumcm', 'mcm')) { $result.mode = $m; $result.mode_source = '.competition 文件' }
        }
    }
    if ($result.mode -eq 'unset') {
        $result.notes += '竞赛模式未确定：需在对话中确认一次（国赛 or 美赛），再写回本文件'
    }
}

# ------------------------------------------------------------------ MATLAB
$cands = @(@(
    (Get-Command matlab -ErrorAction SilentlyContinue | Select-Object -First 1).Source,
    'D:\Program Files\MATLAB\R2025a\bin\matlab.exe',
    'C:\Program Files\MATLAB\R2025a\bin\matlab.exe'
) | Where-Object { $_ -and (Test-Path $_) } | Select-Object -Unique)

if ($cands) {
    $exe = $cands[0]
    $result.matlab.exe = $exe
    try {
        $job = Start-Job -ScriptBlock {
            param($e)
            & $e -batch "disp(version); disp('MCM_ENV_OK');"
        } -ArgumentList $exe
        $done = Wait-Job $job -Timeout $TimeoutSec
        if ($done) {
            $out = Receive-Job $job -ErrorAction SilentlyContinue | Out-String
            if ($out -match 'MCM_ENV_OK') {
                $result.matlab.available = $true
                $mm = [regex]::Match($out, '(?m)^(\d+\.\d+\.\d+\.\d+)')
                if ($mm.Success) { $result.matlab.version = $mm.Groups[1].Value }
            }
            else { $result.matlab.error = 'batch 返回异常输出' }
        }
        else {
            $result.matlab.error = "启动超过 $TimeoutSec s（首次启动或许可证问题）"
            Stop-Job $job -ErrorAction SilentlyContinue
        }
        Remove-Job $job -Force -ErrorAction SilentlyContinue
    }
    catch { $result.matlab.error = "$_" }
}
else { $result.matlab.error = '未找到 matlab.exe' }

# ------------------------------------------------------------------ Python
$py = (Get-Command python -ErrorAction SilentlyContinue | Select-Object -First 1).Source
if ($py) {
    $result.python.exe = $py
    try {
        $probe = @'
import sys, importlib.util, json
mods = ["numpy","scipy","matplotlib","pandas","openpyxl","statsmodels","sklearn","networkx","pulp","PIL","SALib"]
out = {"version": sys.version.split()[0], "packages": {}}
for m in mods:
    try:
        out["packages"][m] = importlib.util.find_spec(m) is not None
    except Exception:
        out["packages"][m] = False
print("MCM_PY " + json.dumps(out))
'@
        $tmp = Join-Path $env:TEMP ("mcm_env_{0}.py" -f ([guid]::NewGuid().ToString('N')))
        Set-Content -Path $tmp -Value $probe -Encoding UTF8
        $raw = & $py $tmp 2>&1 | Out-String
        Remove-Item $tmp -Force -ErrorAction SilentlyContinue
        $m = [regex]::Match($raw, 'MCM_PY (.+)$', 'Multiline')
        if ($m.Success) {
            $obj = $m.Groups[1].Value | ConvertFrom-Json
            $result.python.version = $obj.version
            $result.python.available = $true
            foreach ($k in $obj.packages.PSObject.Properties) {
                $result.python.packages[$k.Name] = [bool]$k.Value
                if (-not $k.Value) { $result.python.missing += $k.Name }
            }
        }
        else { $result.notes += 'python 存在但依赖探测失败' }
    }
    catch { $result.notes += "python 探测异常：$_" }
}
else { $result.notes += '未找到 python.exe' }

# ------------------------------------------------------------------ LaTeX / PDF
foreach ($t in @('xelatex', 'latexmk', 'pdflatex')) {
    $p = (Get-Command $t -ErrorAction SilentlyContinue | Select-Object -First 1).Source
    if ($p) {
        $result.latex.available = $true
        if ($t -eq 'xelatex') { $result.latex.xelatex = $p }
        if ($t -eq 'latexmk') { $result.latex.latexmk = $p }
    }
}
foreach ($t in @('pdfinfo', 'pdftotext', 'pdffonts', 'pdftoppm')) {
    $p = (Get-Command $t -ErrorAction SilentlyContinue | Select-Object -First 1).Source
    if ($p) { $result.pdf_tools.available = $true; $result.pdf_tools[$t] = $p }
}
$result.misc.git = (Get-Command git -ErrorAction SilentlyContinue | Select-Object -First 1).Source
$result.misc.node = (Get-Command node -ErrorAction SilentlyContinue | Select-Object -First 1).Source

# ------------------------------------------------------------------ 判定
if ($result.matlab.available) { $result.engine = 'matlab' }
elseif ($result.python.available) { $result.engine = 'python' }
else { $result.engine = 'none' }

if ($result.engine -eq 'matlab' -and $result.python.available) {
    $result.notes += '两个引擎都可用：选一个，产物必须同名同位置，一篇论文只用一套数字'
}
if (-not $result.latex.available) { $result.notes += '缺 LaTeX（xelatex）：无法出 PDF，必须补齐' }
if (-not $result.pdf_tools.available) { $result.notes += '缺 poppler 工具：页数/字体检查会降级' }

# ------------------------------------------------------------------ 输出
Write-Output '=== 数学建模环境自检 ==='
Write-Output ("项目目录 : {0}" -f $result.project_root)
Write-Output ("竞赛模式 : {0}{1}" -f $result.mode,
    $(if ($result.mode_source) { "（来源：$($result.mode_source)）" } else { '' }))
Write-Output ("MATLAB   : {0} {1}" -f $(if ($result.matlab.available) { 'OK' } else { 'NG' }),
    $(if ($result.matlab.version) { $result.matlab.version } else { $result.matlab.error }))
Write-Output ("Python   : {0} {1}" -f $(if ($result.python.available) { 'OK' } else { 'NG' }), $result.python.version)
if ($result.python.available) {
    $have = ($result.python.packages.GetEnumerator() | Where-Object { $_.Value } | ForEach-Object { $_.Name }) -join ', '
    Write-Output ("  已装   : {0}" -f $have)
    if ($result.python.missing) { Write-Output ("  缺     : {0}" -f ($result.python.missing -join ', ')) }
}
Write-Output ("LaTeX    : {0} {1}" -f $(if ($result.latex.available) { 'OK' } else { 'NG' }), $result.latex.xelatex)
Write-Output ("PDF 工具 : {0}" -f $(if ($result.pdf_tools.available) { 'OK' } else { 'NG' }))
Write-Output ("推荐引擎 : {0}" -f $result.engine.ToUpper())
foreach ($n in $result.notes) { Write-Output ("注意     : {0}" -f $n) }

Write-Output ''
if ($result.mode -eq 'cumcm') {
    Write-Output '格式要点（国赛）: 中文；正文与页数以当届《格式规范》为准（承诺书/编号页/摘要页的顺序按官方文件，不臆断）；附录=支撑材料清单+全部完整源码'
}
elseif ($result.mode -eq 'mcm') {
    Write-Output '格式要点（美赛）: 英文；全篇 25 页（含摘要页/目录/附录）；>=12 pt；Summary Sheet 在第 1 页；AI 报告附于 25 页之后'
}
else {
    Write-Output '格式要点: 未确定竞赛模式，先确认国赛 or 美赛，不要按另一竞赛的默认值排版'
}

$jsonPath = Join-Path $ProjectRoot '.mcm_env.json'
try {
    $result | ConvertTo-Json -Depth 6 | Set-Content -Path $jsonPath -Encoding UTF8
    Write-Output ("已写入   : {0}" -f $jsonPath)
} catch { Write-Output "写 JSON 失败：$_" }

if ($result.engine -eq 'none') { exit 2 }
exit 0
