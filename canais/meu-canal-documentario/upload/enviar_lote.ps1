# Envia 1 ou mais vídeos da MESMA pasta pelo YouTube Studio só com cliques REAIS (sem a extensão).
# Descoberto em 12/11/2026: com a extensão Claude in Chrome conectada (barra "Claude começou a depurar esse navegador"),
# o Chrome NÃO abre a janela de arquivos. Por isso este script: fecha a barra (Cancelar), abre Criar → Enviar vídeos,
# clica em "Selecionar arquivos" e escolhe os arquivos na janela Abrir. Os vídeos ficam como RASCUNHO (privado);
# depois preencha cada um pela extensão em Conteúdo → "Editar rascunho".
# Uso: powershell -File enviar_lote.ps1 -Pasta "C:\...\publicado" -Arquivos a.mp4,b.mp4,c.mp4
param([Parameter(Mandatory)][string]$Pasta, [Parameter(Mandatory)][string[]]$Arquivos, [int]$Tentativas = 3)
$ErrorActionPreference = 'Stop'
$Arquivos = @($Arquivos | ForEach-Object { $_ -split ',' } | ForEach-Object { $_.Trim() } | Where-Object { $_ })  # -File passa "a,b,c" como 1 texto
foreach ($a in $Arquivos) { if (-not (Test-Path (Join-Path $Pasta $a))) { throw "arquivo não existe: $a" } }
Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes, System.Windows.Forms
Add-Type @"
using System; using System.Runtime.InteropServices;
public static class WL {
  [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
  [DllImport("user32.dll")] public static extern void mouse_event(uint f, uint x, uint y, uint d, IntPtr e);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
}
"@
[WL]::SetProcessDPIAware() | Out-Null
$A = [System.Windows.Automation.AutomationElement]; $root = $A::RootElement
function Nome($n) { New-Object System.Windows.Automation.PropertyCondition($A::NameProperty, $n) }
function Clica($el) { $r = $el.Current.BoundingRectangle; [WL]::SetCursorPos([int]($r.X + $r.Width / 2), [int]($r.Y + $r.Height / 2)) | Out-Null; Start-Sleep -Milliseconds 200
  [WL]::mouse_event(2, 0, 0, 0, [IntPtr]::Zero); Start-Sleep -Milliseconds 80; [WL]::mouse_event(4, 0, 0, 0, [IntPtr]::Zero) }
function Espera($pai, $nome, $seg) { for ($i = 0; $i -lt $seg; $i++) { $e = $pai.FindFirst('Descendants', (Nome $nome)); if ($e) { return $e }; Start-Sleep 1 }; return $null }
$dlgCond = New-Object System.Windows.Automation.PropertyCondition($A::ClassNameProperty, '#32770')

$janelas = $root.FindAll('Children', (New-Object System.Windows.Automation.PropertyCondition($A::ClassNameProperty, 'Chrome_WidgetWin_1')))
$win = $null  # sempre ativar a aba do grupo pela faixa (o título da janela pode ser de uma aba do usuário)
if (-not $win) {
  # aba do Studio aberta mas não ativa (Chrome aberto por Start-Process deixa about:blank na frente): ativa pela faixa de abas (13/11/2026)
  $tabCond = New-Object System.Windows.Automation.PropertyCondition($A::ControlTypeProperty, [System.Windows.Automation.ControlType]::TabItem)
  foreach ($w in $janelas) {
    # SÓ a aba do grupo do Claude ("parte do grupo"): o Chrome restaura abas do Studio do usuário e o 1º achado era uma delas (13/11/2026)
    $t = $w.FindAll('Descendants', $tabCond) | Where-Object { $_.Current.Name -like '*YouTube Studio*' -and $_.Current.Name -like '*parte do grupo*' } | Select-Object -First 1
    if ($t) { $t.GetCurrentPattern([System.Windows.Automation.SelectionItemPattern]::Pattern).Select(); $win = $w; Start-Sleep -Milliseconds 800; break }
  }
}
if (-not $win) { throw 'Chrome com o YouTube Studio na frente não encontrado' }
$dlg = $null
for ($t = 1; $t -le $Tentativas -and -not $dlg; $t++) {
  [WL]::SetForegroundWindow([IntPtr]$win.Current.NativeWindowHandle) | Out-Null; Start-Sleep -Milliseconds 700
  # 1. fecha a barra de depuração da extensão (ela bloqueia a janela de arquivos)
  $bar = $win.FindAll('Descendants', (Nome 'Cancelar')) | Where-Object { $_.Current.BoundingRectangle.Y -lt 200 } | Select-Object -First 1
  if ($bar) { Clica $bar; Start-Sleep 2 }
  # 2. Criar → Enviar vídeos (se o diálogo ainda não estiver aberto)
  $sel = $win.FindFirst('Descendants', (Nome 'Selecionar arquivos'))
  if (-not $sel) {
    $criar = Espera $win 'Criar' 5; if (-not $criar) { Write-Output "tentativa $t : botão Criar não achado"; continue }
    Clica $criar; Start-Sleep 2
    $env_ = Espera $win 'Enviar vídeos' 5; if (-not $env_) { Write-Output "tentativa $t : menu Enviar vídeos não achado"; continue }
    Clica $env_; Start-Sleep 3
    $sel = Espera $win 'Selecionar arquivos' 8
  }
  if (-not $sel) { Write-Output "tentativa $t : Selecionar arquivos não achado"; continue }
  Clica $sel
  for ($i = 0; $i -lt 12 -and -not $dlg; $i++) { Start-Sleep -Milliseconds 700; $dlg = $root.FindFirst('Descendants', $dlgCond) }
  if (-not $dlg) { Write-Output "tentativa $t : janela Abrir não apareceu"; Start-Sleep 2 }
}
if (-not $dlg) { throw "janela Abrir falhou nas $Tentativas tentativas" }

# 3. pasta, depois os nomes entre aspas (seleção múltipla)
[WL]::SetForegroundWindow([IntPtr]$dlg.Current.NativeWindowHandle) | Out-Null; Start-Sleep -Milliseconds 400
$esc = { param($s) [regex]::Replace($s, '[+^%~(){}\[\]]', '{$0}') }
[System.Windows.Forms.SendKeys]::SendWait('%n'); Start-Sleep -Milliseconds 200
[System.Windows.Forms.SendKeys]::SendWait((& $esc $Pasta)); Start-Sleep -Milliseconds 300
[System.Windows.Forms.SendKeys]::SendWait('{ENTER}'); Start-Sleep 1
$lista = if ($Arquivos.Count -eq 1) { $Arquivos[0] } else { ($Arquivos | ForEach-Object { '"' + $_ + '"' }) -join ' ' }
[System.Windows.Forms.SendKeys]::SendWait('%n'); Start-Sleep -Milliseconds 200
[System.Windows.Forms.SendKeys]::SendWait((& $esc $lista)); Start-Sleep -Milliseconds 300
[System.Windows.Forms.SendKeys]::SendWait('{ENTER}'); Start-Sleep 2
if ($root.FindFirst('Descendants', $dlgCond)) { throw 'a janela Abrir continua aberta' }
"ok: $($Arquivos -join ', ') enviados pela janela Abrir (ficam como rascunho)"
