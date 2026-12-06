# Envio pelo YouTube Studio navegando pela janela "Abrir" do Windows.
# Faz um clique REAL de mouse no botão "Selecionar arquivos" do Chrome (a extensão
# não consegue abrir a janela de arquivos) e digita o caminho do vídeo na janela "Abrir".
# Uso: powershell -File abrir_arquivo.ps1 -Arquivo "C:\...\video.mp4" [-Botao "Selecionar arquivos"] [-X <px> -Y <px>]
# -X/-Y (12/11/2026): centro do botão em coordenadas da PÁGINA (getBoundingClientRect via javascript_tool).
#   Usado quando a acessibilidade do Windows não enxerga o diálogo (o botão some da árvore UIA).
#   O script soma a posição do Documento da aba na tela. Também ativa sozinho a aba "YouTube Studio".
# -Tentativas (padrão 5): não desiste na primeira; alterna acessibilidade e -X/-Y. Pedaços só depois de 2 rodadas inteiras falharem.
param([Parameter(Mandatory)][string]$Arquivo, [string]$Botao = 'Selecionar arquivos', [double]$X = -1, [double]$Y = -1, [int]$Tentativas = 5)
$ErrorActionPreference = 'Stop'
if (-not (Test-Path $Arquivo)) { throw "arquivo não existe: $Arquivo" }
Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes, System.Windows.Forms
Add-Type @"
using System; using System.Runtime.InteropServices;
public static class W {
  [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
  [DllImport("user32.dll")] public static extern void mouse_event(uint f, uint x, uint y, uint d, IntPtr e);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
}
"@
[W]::SetProcessDPIAware() | Out-Null
$A = [System.Windows.Automation.AutomationElement]
$root = $A::RootElement

# 1. janela do Chrome com o Studio
$janelas = $root.FindAll('Children', (New-Object System.Windows.Automation.PropertyCondition($A::ClassNameProperty, 'Chrome_WidgetWin_1')))
$win = $janelas | Where-Object { $_.Current.Name -like '*YouTube Studio*' } | Select-Object -First 1
if (-not $win) {
  # aba do Studio aberta mas não ativa (ex.: about:blank na frente): ativa pela faixa de abas (12/11/2026)
  $tabCond = New-Object System.Windows.Automation.PropertyCondition($A::ControlTypeProperty, [System.Windows.Automation.ControlType]::TabItem)
  foreach ($w in $janelas) {
    $t = $w.FindAll('Descendants', $tabCond) | Where-Object { $_.Current.Name -like '*YouTube Studio*' } | Select-Object -First 1
    if ($t) { $t.GetCurrentPattern([System.Windows.Automation.SelectionItemPattern]::Pattern).Select(); $win = $w; Start-Sleep -Milliseconds 800; break }
  }
}
if (-not $win) { throw 'janela do Chrome com o YouTube Studio não encontrada (a aba do Studio precisa estar ativa)' }
[W]::SetForegroundWindow([IntPtr]$win.Current.NativeWindowHandle) | Out-Null
Start-Sleep -Milliseconds 600

# 2 a 4. NÃO desistir na primeira (regra do usuário, 12/11/2026): várias tentativas,
# alternando acessibilidade e coordenada da página (-X/-Y), refocando o Chrome entre elas.
$dlgCond = New-Object System.Windows.Automation.PropertyCondition($A::ClassNameProperty, '#32770')
$docCond = New-Object System.Windows.Automation.PropertyCondition($A::ControlTypeProperty, [System.Windows.Automation.ControlType]::Document)
$cond = New-Object System.Windows.Automation.PropertyCondition($A::NameProperty, $Botao)
# ATENÇÃO: PowerShell não diferencia maiúsculas: $x local apagava o parâmetro $X (bug corrigido 12/11). Use $cx/$cy.
$dlg = $null; $erros = @()
for ($t = 1; $t -le $Tentativas -and -not $dlg; $t++) {
  try {
    [W]::SetForegroundWindow([IntPtr]$win.Current.NativeWindowHandle) | Out-Null
    Start-Sleep -Milliseconds 600
    $cx = $null
    # ordem: acessibilidade; se não achar o botão (ou nas tentativas pares), coordenada da página
    $usarXY = ($X -ge 0 -and $Y -ge 0) -and ($t % 2 -eq 0)
    if (-not $usarXY) {
      $btn = $null
      for ($i = 0; $i -lt 5 -and -not $btn; $i++) { $btn = $win.FindFirst('Descendants', $cond); if (-not $btn) { Start-Sleep 1 } }
      if ($btn) { $r = $btn.Current.BoundingRectangle; $cx = [int]($r.X + $r.Width / 2); $cy = [int]($r.Y + $r.Height / 2) }
    }
    if (-not $cx -and $X -ge 0 -and $Y -ge 0) {
      $doc = $win.FindFirst('Descendants', $docCond)
      if ($doc) { $d = $doc.Current.BoundingRectangle; $cx = [int]($d.X + $X); $cy = [int]($d.Y + $Y) }
    }
    if (-not $cx) { throw "botão '$Botao' não encontrado (passe -X/-Y com getBoundingClientRect)" }

    # 3. clique real
    [W]::SetCursorPos($cx, $cy) | Out-Null; Start-Sleep -Milliseconds 200
    [W]::mouse_event(0x2, 0, 0, 0, [IntPtr]::Zero); Start-Sleep -Milliseconds 80
    [W]::mouse_event(0x4, 0, 0, 0, [IntPtr]::Zero)

    # 4. janela "Abrir" (#32770) do Chrome
    for ($i = 0; $i -lt 15 -and -not $dlg; $i++) { Start-Sleep -Milliseconds 700; $dlg = $root.FindFirst('Descendants', $dlgCond) }
    if (-not $dlg) { throw "a janela Abrir não apareceu (clique em $cx,$cy)" }
  } catch {
    $erros += "tentativa $t : $($_.Exception.Message)"
    Write-Output "falhou $($erros[-1]); tentando de novo"
    Start-Sleep 3
  }
}
if (-not $dlg) { throw "janela Abrir falhou nas $Tentativas tentativas: $($erros -join ' | ')" }

# 5. caminho no campo "Nome" e Enter
# o campo "Nome" não aparece como Edit na árvore; ele já vem com o foco. Alt+N garante o foco nele.
[W]::SetForegroundWindow([IntPtr]$dlg.Current.NativeWindowHandle) | Out-Null
Start-Sleep -Milliseconds 400
$esc = [regex]::Replace($Arquivo, '[+^%~(){}\[\]]', '{$0}')
[System.Windows.Forms.SendKeys]::SendWait('%n')
Start-Sleep -Milliseconds 200
[System.Windows.Forms.SendKeys]::SendWait($esc)
Start-Sleep -Milliseconds 300
[System.Windows.Forms.SendKeys]::SendWait('{ENTER}')
Start-Sleep 2
if ($root.FindFirst('Descendants', (New-Object System.Windows.Automation.PropertyCondition($A::ClassNameProperty, '#32770')))) { throw 'a janela Abrir continua aberta' }
"ok: $([IO.Path]::GetFileName($Arquivo)) enviado pela janela Abrir"
