# SPDX-License-Identifier: GPL-3.0-or-later
# Portable capture controls; never calls NR installation or OptiScaler configuration.
foreach($name in @('MagpieControls','MagpieCompatibilityNotice','MagpieCompatibilityText','FgNativePage','MagpiePage','MagpieRemove','MagpieConfigure','MagpieConfigureState','MagpieHeading','MagpieNote','Magpie3D','MagpiePreview','MagpieStart','MagpieOpen','MagpieStop','MagpieState',
    'MagpieBasicsHeading','MagpieCornerLabel','MagpieCorner','MagpieCompact','MagpieGpu',
    'MagpieOpacityLabel','MagpieOpacity','MagpieOpacityValue','MagpieScaleLabel','MagpieScale','MagpieScaleValue',
    'MagpieSave','MagpieReload','MagpieProfilerNote','MagpieProfilerState')) {
    $script:Ui[$name]=$script:Window.FindName($name)
    if(-not $script:Ui[$name]){throw "Missing Magpie control: $name"}
}
foreach($name in @('MagpiePacingHeading','MagpiePacingModeLabel','MagpiePacingMode','MagpieBaseFpsLabel','MagpieBaseFps','MagpiePacingSave','MagpieAllowTearing','MagpiePacingNote','MagpiePacingState')) {
    $script:Ui[$name]=$script:Window.FindName($name)
    if(-not $script:Ui[$name]){throw "Missing Magpie pacing control: $name"}
}
function Set-MagpieLanguage {
    $pt=$script:Language -eq 'pt'
    $script:Ui.FgNativePage.Header='XeMFG — DX12'
    $script:Ui.MagpiePage.Header='Magpie — DX11'
    $script:Ui.MagpieConfigure.Content=$(if($pt){'Instalar XeFG'}else{'Install XeFG'})
    $script:Ui.MagpieRemove.Content=$(if($pt){'Remover XeFG'}else{'Remove XeFG'})
    $script:Ui.MagpieConfigure.ToolTip=$(if($pt){'Prepara o perfil para o executável selecionado no Setup, mesmo com o jogo fechado. Não copia DLLs para o jogo.'}else{'Prepares a profile for the Setup executable, even with the game closed. Does not copy DLLs into the game.'})
    if($script:Window.Title -notmatch 'DX11-Magpie'){$script:Window.Title+=' — DX11-Magpie'}
    $script:Ui.MagpieHeading.Text=$(if($pt){'XeSS FG por captura — Magpie experimental'}else{'Capture XeSS FG — Magpie experimental'})
    $script:Ui.MagpieNote.Text=$(if($pt){'Usa o jogo selecionado no Setup, inclusive DX11 de 32 bits sem FSR/XeSS. Abra-o em janela ou sem bordas. Primeiro compare a prévia sem FG; depois teste 2×. Volte ao jogo para ativar; trocar de janela pausa os efeitos. Não instala arquivos no jogo. Use apenas um FG por vez. Este Magpie tem configurações próprias; a interface avançada usa os idiomas do upstream (inglês disponível).'}else{'Uses the game selected in Setup, including 32-bit DX11 without FSR/XeSS. Open it in windowed/borderless mode. Compare preview without FG first, then 2x. Return to the game to activate; switching windows pauses effects. No files installed in games. Use only one FG at a time. This Magpie has its own settings; its advanced UI uses upstream languages (English available).'})
    $script:Ui.MagpiePreview.Content=$(if($pt){'Prévia sem FG'}else{'Preview without FG'})
    $script:Ui.Magpie3D.Content=$(if($pt){'Jogo 3D / mouse capturado (ex.: BioShock)'}else{'3D game / captured mouse (e.g. BioShock)'})
    $script:Ui.MagpieStart.Content=$(if($pt){'Iniciar XeSS FG 2×'}else{'Start XeSS FG 2x'})
    $script:Ui.MagpieOpen.Content=$(if($pt){'Abrir painel Magpie'}else{'Open Magpie panel'})
    $script:Ui.MagpieStop.Content=$(if($pt){'Parar Magpie'}else{'Stop Magpie'})
    $script:Ui.MagpieBasicsHeading.Text=$(if($pt){'Profiler — configurações básicas'}else{'Profiler — basic settings'})
    $script:Ui.MagpieCornerLabel.Text=$(if($pt){'Posição:'}else{'Position:'})
    $corners=$(if($pt){@{'top-left'='Superior esquerda';'top-right'='Superior direita';'bottom-left'='Inferior esquerda';'bottom-right'='Inferior direita';'custom'='Personalizada no jogo'}}else{@{'top-left'='Top left';'top-right'='Top right';'bottom-left'='Bottom left';'bottom-right'='Bottom right';'custom'='Custom in-game'}})
    foreach($item in $script:Ui.MagpieCorner.Items){$item.Content=$corners[[string]$item.Tag]}
    $script:Ui.MagpieCompact.Content=$(if($pt){'Modo compacto (HUD)'}else{'Compact mode (HUD)'})
    $script:Ui.MagpieGpu.Content=$(if($pt){'GPU no modo compacto'}else{'GPU in compact mode'})
    $script:Ui.MagpieOpacityLabel.Text=$(if($pt){'Opacidade:'}else{'Opacity:'})
    $script:Ui.MagpieScaleLabel.Text=$(if($pt){'Tamanho:'}else{'Size:'})
    $script:Ui.MagpieSave.Content=$(if($pt){'Salvar opções do profiler'}else{'Save profiler settings'})
    $script:Ui.MagpieReload.Content=$(if($pt){'Recarregar opções'}else{'Reload settings'})
    $script:Ui.MagpieProfilerNote.Text=$(if($pt){'End abre/fecha o profiler do Magpie durante a captura iniciada por este painel, com o jogo em foco. O XeMFG DX12 também usa End. Pare somente o Magpie para salvar opções; elas valem no próximo início. Ajustes avançados permanecem no profiler in-game.'}else{'End toggles the Magpie profiler during capture started from this panel, with the game focused. DX12 XeMFG also uses End. Stop only Magpie to save settings; they apply on its next start. Advanced settings stay in the in-game profiler.'})
    $script:Ui.MagpiePacingHeading.Text=$(if($pt){'Cadência do XeSS FG'}else{'XeSS FG pacing'})
    $script:Ui.MagpiePacingModeLabel.Text=$(if($pt){'Modo:'}else{'Mode:'})
    $script:Ui.MagpieBaseFpsLabel.Text=$(if($pt){'FPS base:'}else{'Base FPS:'})
    $script:Ui.MagpiePacingSave.Content=$(if($pt){'Salvar cadência'}else{'Save pacing'})
    $script:Ui.MagpieAllowTearing.Content=$(if($pt){'Permitir apresentação sem sincronização fixa (AllowTearing)'}else{'Allow presentation without fixed synchronization (AllowTearing)'})
    $script:Ui.MagpieAllowTearing.ToolTip=$(if($pt){'Para Base personalizada e Sem limite automático. Corrigiu o bloqueio 37/75 com NR no teste. Pode causar cortes na imagem; desmarque para restaurar a apresentação padrão. XeLL continua ativo.'}else{'For Custom base and No automatic cap. Resolved the 37/75 stall with NR in testing. May cause tearing; uncheck to restore default presentation. XeLL remains active.'})
    $labels=$(if($pt){@{'auto'='Automático (monitor)';'custom'='Base personalizada';'unlimited'='Sem limite automático'}}else{@{'auto'='Automatic (monitor)';'custom'='Custom base';'unlimited'='No automatic cap'}})
    foreach($item in $script:Ui.MagpiePacingMode.Items){$item.Content=$labels[[string]$item.Tag]}
    Update-MagpiePacingDisplay
    Set-MagpieAvailability ([bool]$script:MagpieBlocked)
}
function Set-MagpieAvailability([bool]$Blocked) {
    $script:MagpieBlocked=$Blocked
    $script:Ui.MagpieControls.IsEnabled=-not $Blocked
    $script:Ui.MagpieControls.Opacity=$(if($Blocked){0.45}else{1.0})
    $script:Ui.MagpieCompatibilityNotice.Visibility=$(if($Blocked){'Visible'}else{'Collapsed'})
    $script:Ui.MagpieCompatibilityText.Text=$(if($script:Language -eq 'pt'){'XeSS FG DX11 bloqueado: este jogo já possui XeMFG DX12 instalado. Use a subaba XeMFG — DX12. Para usar a rota Magpie, remova primeiro o XeMFG pelo botão Remover XeMFG. Isso evita combinar dois geradores de quadros.'}else{'XeSS FG DX11 blocked: native DX12 XeMFG is already installed for this game. Use the XeMFG — DX12 tab. To use Magpie, remove native XeMFG first with Remove XeMFG. This prevents combining two frame generators.'})
}
function Update-MagpieAvailability {
    if($SelfTest){return}
    try{
        $app=[IO.Directory]::GetParent($script:Root).FullName
        $result=Invoke-MagpieBackend @('-B',(Join-Path $script:Root 'scripts\magpie_fg.py'),'compatibility','--root',$app,'--game',$script:Ui.GamePath.Text.Trim())
        Set-MagpieAvailability ([bool]$result.blocked)
    }catch{
        Set-MagpieAvailability $true
        $script:Ui.MagpieCompatibilityText.Text=$_.Exception.Message
    }
}
function Update-MagpiePacingDisplay {
    $mode=[string]$script:Ui.MagpiePacingMode.SelectedItem.Tag
    $pt=$script:Language -eq 'pt'
    $script:Ui.MagpieBaseFps.IsEnabled=($mode -eq 'custom' -and -not $script:MagpieLive)
    $script:Ui.MagpieAllowTearing.IsEnabled=($mode -ne 'auto' -and -not $script:MagpieLive)
    $script:Ui.MagpiePacingNote.Text=$(switch($mode){
        'custom' {if($pt){'Solicita de 15 a 360 FPS de entrada; 60 FPS em 2× pede até 120 FPS de saída. Captura, GPU e monitor podem limitar a entrega.'}else{'Requests 15–360 input FPS; 60 FPS at 2x requests up to 120 output FPS. Capture, GPU and display can limit delivery.'}}
        'unlimited' {if($pt){'Remove o teto automático de FPS do XeLL e mantém o modo de baixa latência. Não remove limites do jogo, da captura ou do monitor.'}else{'Removes the automatic XeLL FPS cap while preserving low latency mode. Game, capture and display limits still apply.'}}
        default {if($pt){'Comportamento original: segue o monitor. Em 75 Hz com 2×, a entrada pode estabilizar em 37,5 FPS.'}else{'Original behavior: follows the monitor. At 75 Hz with 2x, input can settle near 37.5 FPS.'}}
    })
}
function Load-MagpiePacing {
    try {
        $app=[IO.Directory]::GetParent($script:Root).FullName
        $result=Invoke-MagpieBackend @('-B',(Join-Path $script:Root 'scripts\magpie_fg.py'),'pacing','--root',$app)
        $s=$result.pacing
        $script:Ui.MagpiePacingMode.SelectedItem=@($script:Ui.MagpiePacingMode.Items | Where-Object {[string]$_.Tag -eq [string]$s.mode})[0]
        $script:MagpieLastValidBase=[double]$s.base_fps
        $script:Ui.MagpieAllowTearing.IsChecked=($null -eq $s.allow_tearing -or [bool]$s.allow_tearing)
        $script:Ui.MagpieBaseFps.Text=$script:MagpieLastValidBase.ToString('0.##',[Globalization.CultureInfo]::InvariantCulture)
        Update-MagpiePacingDisplay
    }catch{$script:Ui.MagpiePacingState.Text=$_.Exception.Message}
}
function Save-MagpiePacing {
    try {
        $mode=[string]$script:Ui.MagpiePacingMode.SelectedItem.Tag
        $base=$(if($script:MagpieLastValidBase){[double]$script:MagpieLastValidBase}else{[double]60})
        if($mode -eq 'custom'){
            $parsed=[double]0
            if(-not [double]::TryParse($script:Ui.MagpieBaseFps.Text.Replace(',','.'),[Globalization.NumberStyles]::Float,[Globalization.CultureInfo]::InvariantCulture,[ref]$parsed)){throw 'FPS base inválido / Invalid base FPS.'}
            $base=$parsed
        }
        $app=[IO.Directory]::GetParent($script:Root).FullName
        $null=Invoke-MagpieBackend @('-B',(Join-Path $script:Root 'scripts\magpie_fg.py'),'configure-pacing','--root',$app,
            '--pacing-mode',$mode,'--base-fps',$base.ToString('0.##',[Globalization.CultureInfo]::InvariantCulture),
            '--allow-tearing',([int][bool]$script:Ui.MagpieAllowTearing.IsChecked).ToString())
        $script:MagpieLastValidBase=$base
        $script:Ui.MagpiePacingState.Text=$(if($script:Language -eq 'pt'){'Cadência salva; aplicada no próximo início do Magpie.'}else{'Pacing saved; applies on the next Magpie start.'})
        return $true
    }catch{$script:Ui.MagpiePacingState.Text=$_.Exception.Message;return $false}
}
function Invoke-MagpieBackend([string[]]$CallArgs) {
    $answer=(& (Join-Path $script:Root 'python\python.exe') @CallArgs | Out-String | ConvertFrom-Json)
    if(-not $answer.ok){throw [string]$answer.error}
    return $answer.magpie
}
function Load-MagpieSettings {
    try {
        $app=[IO.Directory]::GetParent($script:Root).FullName
        $result=Invoke-MagpieBackend @('-B',(Join-Path $script:Root 'scripts\magpie_fg.py'),'settings','--root',$app)
        $s=$result.settings
        $script:Ui.MagpieCorner.SelectedItem=@($script:Ui.MagpieCorner.Items | Where-Object {[string]$_.Tag -eq [string]$s.corner})[0]
        $script:Ui.MagpieCompact.IsChecked=[bool]$s.compact
        $script:Ui.MagpieGpu.IsChecked=[bool]$s.gpu
        $script:Ui.MagpieOpacity.Value=[Math]::Max(35,[Math]::Min(100,[int]$s.opacity))
        $script:Ui.MagpieScale.Value=[Math]::Max(75,[Math]::Min(160,[int]$s.scale))
        $script:Ui.MagpieProfilerState.Text=$(if($script:Language -eq 'pt'){'Opções lidas da configuração portátil do Magpie.'}else{'Settings loaded from the portable Magpie configuration.'})
    }catch{$script:Ui.MagpieProfilerState.Text=$_.Exception.Message}
}
function Save-MagpieSettings {
    try {
        $app=[IO.Directory]::GetParent($script:Root).FullName
        $callArgs=@('-B',(Join-Path $script:Root 'scripts\magpie_fg.py'),'configure-overlay','--root',$app,
            '--corner',[string]$script:Ui.MagpieCorner.SelectedItem.Tag,
            '--compact',[string][int][bool]$script:Ui.MagpieCompact.IsChecked,
            '--gpu',[string][int][bool]$script:Ui.MagpieGpu.IsChecked,
            '--opacity',[string][int][Math]::Round($script:Ui.MagpieOpacity.Value),
            '--scale',[string][int][Math]::Round($script:Ui.MagpieScale.Value))
        $null=Invoke-MagpieBackend $callArgs
        $script:Ui.MagpieProfilerState.Text=$(if($script:Language -eq 'pt'){'Opções salvas. Inicie o Magpie e use End no jogo.'}else{'Settings saved. Start Magpie and press End in-game.'})
    }catch{$script:Ui.MagpieProfilerState.Text=$_.Exception.Message}
}
function Invoke-MagpieAction([string]$Action) {
    $script:MagpieError=''
    try {
        if($Action -in @('start','preview','configure-game')){if(-not (Save-MagpiePacing)){return}}
        $app=[IO.Directory]::GetParent($script:Root).FullName
        $argsList=@('-B',(Join-Path $script:Root 'scripts\magpie_fg.py'),$Action,'--root',$app)
        if($Action -in @('start','preview','configure-game','remove-game')){
            $argsList+=@('--game',[string]$script:Ui.GamePath.Text)
            if($script:Ui.Magpie3D.IsChecked){$argsList+='--game3d'}
        }
        $null=Invoke-MagpieBackend $argsList
        if($Action -in @('configure-game','remove-game') -and $script:GameResult){$script:GamesDue=$true}
        if($Action -eq 'configure-game'){
            $script:Ui.MagpieConfigureState.Text=$(if($script:Language -eq 'pt'){'Configurado para: '+$script:Ui.GamePath.Text+'. Abra o jogo em janela/sem bordas e clique em Iniciar XeSS FG 2×.'}else{'Configured for: '+$script:Ui.GamePath.Text+'. Open the game in windowed/borderless mode and click Start XeSS FG 2x.'})
        }
        if($Action -eq 'remove-game'){$script:Ui.MagpieConfigureState.Text=$(if($script:Language -eq 'pt'){'XeFG removido do perfil deste jogo.'}else{'XeFG removed from this game profile.'})}
        Update-MagpieStatus
    } catch {$script:MagpieError=$_.Exception.Message;$script:Ui.MagpieState.Text=$script:MagpieError}
}
function Update-MagpieInstallButtons([bool]$Live) {
    $app=[IO.Directory]::GetParent($script:Root).FullName
    $game=[string]$script:Ui.GamePath.Text
    $installed=$false
    $registry=Read-Json (Join-Path $app 'magpie-bridge\work\installed-games.json')
    $entry=$null
    if($registry -and $registry.games){$entry=$registry.games.PSObject.Properties | Where-Object {$_.Name -eq $game} | Select-Object -First 1}
    if($entry){$installed=$null -ne $entry.Value}else{
        $legacy=Read-Json (Join-Path $app 'magpie-bridge\work\selected-game.json')
        $installed=$legacy -and [string]$legacy.game -eq $game
    }
    $script:Ui.MagpieConfigure.IsEnabled=(-not $Live -and -not $installed -and $game -ne '')
    $script:Ui.MagpieConfigure.Opacity=$(if($script:Ui.MagpieConfigure.IsEnabled){1.0}else{0.45})
    $script:Ui.MagpieRemove.IsEnabled=(-not $Live -and $installed)
}
function Update-MagpieStatus {
    $app=[IO.Directory]::GetParent($script:Root).FullName
    $pt=$script:Language -eq 'pt'
    $state=Read-Json (Join-Path $app 'magpie-bridge\work\session.json')
    $live=$false
    if($state){
        $p=Get-Process -Id ([int]$state.pid) -ErrorAction SilentlyContinue
        if($p){try{$live=$p.Path -eq (Join-Path $app 'magpie\Magpie.exe') -and $p.Path -eq [string]$state.identity.path -and $p.StartTime.ToFileTimeUtc() -eq [long]$state.identity.created}catch{}}
    }
    $script:Ui.MagpieStop.IsEnabled=$live
    $script:Ui.MagpieStart.IsEnabled=-not $live
    Update-MagpieInstallButtons $live
    $script:Ui.MagpiePreview.IsEnabled=-not $live
    $script:Ui.Magpie3D.IsEnabled=-not $live
    $script:MagpieLive=$live
    foreach($name in @('MagpiePacingMode','MagpiePacingSave')){$script:Ui[$name].IsEnabled=-not $live}
    Update-MagpiePacingDisplay
    foreach($name in @('MagpieSave','MagpieCorner','MagpieCompact','MagpieGpu','MagpieOpacity','MagpieScale')){$script:Ui[$name].IsEnabled=-not $live}
    if($script:MagpieError){$script:Ui.MagpieState.Text=$script:MagpieError;return}
    if($live){
        $script:Ui.MagpieState.Text=$(if($pt){'Magpie ativo ('+[string]$state.mode+'). Volte ao jogo selecionado. Confira captura/FPS no profiler do Magpie; processo ativo não comprova ganho de FPS.'}else{'Magpie active ('+[string]$state.mode+'). Return to the selected game. Check capture/FPS in the Magpie profiler; an active process does not prove an FPS gain.'})
    }else{
        $script:Ui.MagpieState.Text=$(if($pt){'Magpie parado. Abra o jogo do Setup e inicie a prévia sem FG. NR e XeMFG nativo permanecem independentes.'}else{'Magpie stopped. Open the Setup game and start preview without FG. NR and native XeMFG remain independent.'})
    }
}
$script:Ui.MagpiePreview.Add_Click({Invoke-MagpieAction 'preview'})
$script:Ui.MagpieConfigure.Add_Click({Invoke-MagpieAction 'configure-game'})
$script:Ui.MagpieRemove.Add_Click({Invoke-MagpieAction 'remove-game'})
$script:Ui.GamePath.Add_TextChanged({$script:Ui.MagpieConfigureState.Text='';Update-MagpieInstallButtons ([bool]$script:MagpieLive);Update-MagpieAvailability})
$script:Ui.MagpieStart.Add_Click({Invoke-MagpieAction 'start'})
$script:Ui.MagpieOpen.Add_Click({Invoke-MagpieAction 'open'})
$script:Ui.MagpieStop.Add_Click({Invoke-MagpieAction 'stop'})
$script:Ui.MagpieSave.Add_Click({Save-MagpieSettings})
$script:Ui.MagpieReload.Add_Click({Load-MagpieSettings;Load-MagpiePacing})
$script:Ui.MagpiePacingSave.Add_Click({$null=Save-MagpiePacing})
$script:Ui.MagpiePacingMode.Add_SelectionChanged({Update-MagpiePacingDisplay})
$script:Ui.MagpieOpacity.Add_ValueChanged({$script:Ui.MagpieOpacityValue.Text=('{0:0}%' -f $script:Ui.MagpieOpacity.Value)})
$script:Ui.MagpieScale.Add_ValueChanged({$script:Ui.MagpieScaleValue.Text=('{0:0}%' -f $script:Ui.MagpieScale.Value)})
if($SelfTest){
    $old=$script:Language
    try{
        Set-MagpieAvailability $true
        if($script:Ui.MagpieControls.IsEnabled -or $script:Ui.MagpieCompatibilityNotice.Visibility -ne 'Visible'){throw 'Magpie conflict controls did not lock'}
        Set-MagpieAvailability $false
        if(-not $script:Ui.MagpieControls.IsEnabled -or $script:Ui.MagpieCompatibilityNotice.Visibility -ne 'Collapsed'){throw 'Magpie conflict controls did not unlock'}
        $script:Language='pt';Set-MagpieLanguage
        if($script:Ui.MagpieStart.Content -ne 'Iniciar XeSS FG 2×'){throw 'Magpie PT missing'}
        $script:Language='en';Set-MagpieLanguage
        if($script:Ui.MagpieStart.Content -ne 'Start XeSS FG 2x'){throw 'Magpie EN missing'}
        if($script:Ui.MagpieCorner.Items.Count -ne 5){throw 'Magpie corner options missing'}
        $savedBackend=(Get-Item Function:Invoke-MagpieBackend).ScriptBlock
        $oldCorner=$script:Ui.MagpieCorner.SelectedIndex
        $oldNotice=$script:Ui.MagpieProfilerState.Text
        $oldOpacity=$script:Ui.MagpieOpacity.Value;$oldScale=$script:Ui.MagpieScale.Value
        $oldCompact=$script:Ui.MagpieCompact.IsChecked;$oldGpu=$script:Ui.MagpieGpu.IsChecked
        $oldPacing=$script:Ui.MagpiePacingMode.SelectedIndex;$oldBase=$script:Ui.MagpieBaseFps.Text
        $oldPacingState=$script:Ui.MagpiePacingState.Text;$oldValidBase=$script:MagpieLastValidBase
        $oldTearing=$script:Ui.MagpieAllowTearing.IsChecked
        try {
            function Invoke-MagpieBackend([string[]]$CallArgs) {
                $script:MagpieTestArguments=$CallArgs
                return [pscustomobject]@{settings=[pscustomobject]@{corner='top-left';compact=$true;gpu=$false;opacity=65;scale=125};pacing=[pscustomobject]@{mode='custom';base_fps=59.94;allow_tearing=$true}}
            }
            Load-MagpieSettings
            if($script:MagpieTestArguments[2] -ne 'settings' -or $script:Ui.MagpieCorner.SelectedIndex -ne 0 -or -not $script:Ui.MagpieCompact.IsChecked -or $script:Ui.MagpieGpu.IsChecked -or $script:Ui.MagpieOpacity.Value -ne 65 -or $script:Ui.MagpieScale.Value -ne 125){throw 'Profiler settings did not populate the real controls'}
            $script:Ui.MagpieCorner.SelectedIndex=3
            Save-MagpieSettings
            if($script:MagpieTestArguments[2] -ne 'configure-overlay' -or $script:MagpieTestArguments -notcontains 'bottom-right') {throw 'Profiler Save did not use the selected corner'}
            $script:Language='pt';Set-MagpieLanguage
            if($script:Ui.MagpieCorner.SelectedIndex -ne 3 -or $script:Ui.MagpieCorner.SelectedItem.Content -ne 'Inferior direita'){throw 'Language change reset profiler position'}
            Load-MagpiePacing
            if($script:MagpieTestArguments[2] -ne 'pacing' -or $script:Ui.MagpiePacingMode.SelectedIndex -ne 1 -or -not $script:Ui.MagpieBaseFps.IsEnabled){throw 'Pacing settings did not populate the custom mode'}
            if(-not $script:Ui.MagpieAllowTearing.IsChecked -or -not $script:Ui.MagpieAllowTearing.IsEnabled){throw 'AllowTearing preference did not load'}
            $script:Ui.MagpieBaseFps.Text='59,94'
            $script:Ui.MagpieAllowTearing.IsChecked=$false
            if(-not (Save-MagpiePacing) -or $script:MagpieTestArguments[2] -ne 'configure-pacing' -or $script:MagpieTestArguments -notcontains '59.94'){throw 'Custom base FPS did not use invariant decimal parsing'}
            $flagIndex=[array]::IndexOf($script:MagpieTestArguments,'--allow-tearing')
            if($flagIndex -lt 0 -or $script:MagpieTestArguments[$flagIndex+1] -ne '0'){throw 'AllowTearing checkbox was not saved'}
            $script:Ui.MagpiePacingMode.SelectedIndex=2
            if($script:Ui.MagpieBaseFps.IsEnabled){throw 'Unlimited mode enabled a custom FPS limit'}
            if(-not $script:Ui.MagpieAllowTearing.IsEnabled){throw 'Unlimited mode disabled AllowTearing'}
            $script:Ui.MagpiePacingMode.SelectedIndex=0
            if($script:Ui.MagpieBaseFps.IsEnabled){throw 'Automatic mode enabled a custom FPS limit'}
            if($script:Ui.MagpieAllowTearing.IsEnabled){throw 'Automatic mode enabled AllowTearing'}
        }finally{
            Set-Item Function:Invoke-MagpieBackend -Value $savedBackend
            $script:Ui.MagpieCorner.SelectedIndex=$oldCorner;$script:Ui.MagpieProfilerState.Text=$oldNotice
            $script:Ui.MagpieOpacity.Value=$oldOpacity;$script:Ui.MagpieScale.Value=$oldScale
            $script:Ui.MagpieCompact.IsChecked=$oldCompact;$script:Ui.MagpieGpu.IsChecked=$oldGpu
            $script:Ui.MagpiePacingMode.SelectedIndex=$oldPacing;$script:Ui.MagpieBaseFps.Text=$oldBase
            $script:Ui.MagpiePacingState.Text=$oldPacingState;$script:MagpieLastValidBase=$oldValidBase
            $script:Ui.MagpieAllowTearing.IsChecked=$oldTearing
        }
    }finally{$script:Language=$old;Set-MagpieLanguage}
}
if(-not $SelfTest){
    Update-MagpieAvailability
    Load-MagpieSettings
    Load-MagpiePacing
    $script:MagpieTimer=[Windows.Threading.DispatcherTimer]::new()
    $script:MagpieTimer.Interval=[TimeSpan]::FromSeconds(1)
    $script:MagpieTimer.Add_Tick({try{Update-MagpieStatus}catch{}})
    $script:MagpieTimer.Start()
    $script:Window.Add_Closed({$script:MagpieTimer.Stop();try{Invoke-MagpieAction 'stop'}catch{}})
}
