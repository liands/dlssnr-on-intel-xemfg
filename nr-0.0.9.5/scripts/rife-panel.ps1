# Independent capture FG controls. No NR/OptiScaler installation operations are called.
foreach($name in @('RifeHeading','RifeNote','RifeWidthLabel','RifeFpsLabel','RifeWidth','RifeFps','RifePreview','RifeStart','RifeStop','RifeBenchmark','RifeState')) {
    $script:Ui[$name]=$script:Window.FindName($name)
}
function Set-RifeLanguage {
    $pt=$script:Language -eq 'pt'
    if($script:Window.Title -notmatch 'DX11'){$script:Window.Title+=' — Desenvolvimento DX11'}
    $script:Ui.RifeHeading.Text=$(if($pt){'FG por captura (RIFE) — experimental'}else{'Capture Frame Generation (RIFE) — experimental'})
    $script:Ui.RifeNote.Text=$(if($pt){'Captura a janela do jogo, inclusive jogos de 32 bits sem FSR/XeSS. Abra o jogo em janela ou janela sem bordas. A prévia sem FG acompanha a captura; o limite abaixo vale para o RIFE. Somente um gerador de quadros por vez. Resolução nativa preserva a resolução de entrada e pode ser muito lenta. Reduzir a largura borra os intermediários e pode causar tremulação de nitidez. Há custo de GPU e latência adicional. Ctrl+Alt+F8 encerra a captura.'}else{'Captures the game window, including 32-bit games without FSR/XeSS. Use windowed or borderless mode. Preview follows source capture; the rate limit below applies to RIFE. Use only one frame generator at a time. Native resolution preserves input dimensions and may be very slow. Lower widths blur intermediate frames and can cause sharpness flicker. GPU cost and additional latency apply. Ctrl+Alt+F8 stops capture.'})
    $script:Ui.RifeWidthLabel.Text=$(if($pt){'Largura de processamento:'}else{'Processing width:'})
    $script:Ui.RifeFpsLabel.Text=$(if($pt){'Limite de captura (quadros reais/s):'}else{'Capture limit (real frames/s):'})
    $script:Ui.RifePreview.Content=$(if($pt){'Prévia sem FG'}else{'Preview without FG'})
    $script:Ui.RifeStart.Content=$(if($pt){'Iniciar RIFE 2×'}else{'Start RIFE 2×'})
    $script:Ui.RifeStop.Content=$(if($pt){'Parar captura'}else{'Stop capture'})
    $script:Ui.RifeBenchmark.Content=$(if($pt){'Medir RIFE (sem sobreposição)'}else{'Measure RIFE (no overlay)'})
}
function Invoke-RifeAction([string]$Action) {
    try {
        $app=[IO.Directory]::GetParent($script:Root).FullName
        $python=Join-Path $script:Root 'python\python.exe'
        $bridge=Join-Path $script:Root 'scripts\capture_fg.py'
        $callArgs=@('-B',$bridge,$Action,'--root',$app)
        if($Action -in @('start','preview','benchmark')) {
            $callArgs+=@('--game',[string]$script:Ui.GamePath.Text,'--width',[string]$script:Ui.RifeWidth.SelectedItem.Tag,'--fps',[string]$script:Ui.RifeFps.SelectedItem.Tag)
        }
        $answer=(& $python @callArgs | Out-String | ConvertFrom-Json)
        if(-not $answer.ok){throw [string]$answer.error}
        Update-RifeStatus
    } catch {$script:Ui.RifeState.Text=$_.Exception.Message}
}
function Update-RifeStatus {
    $app=[IO.Directory]::GetParent($script:Root).FullName
    $pt=$script:Language -eq 'pt'
    $session=Read-Json (Join-Path $app 'capture-fg\work\session.json')
    if(-not $session){$script:Ui.RifeStop.IsEnabled=$false;$script:Ui.RifeState.Text=$(if($pt){'RIFE ainda não iniciado. O jogo deve estar aberto.'}else{'RIFE is idle. Open the game before starting.'});return}
    $expected=Join-Path $app ('capture-fg\work\'+[string]$session.session+'.json')
    if([string]$session.session -notmatch '^[0-9a-f]{32}$' -or [string]$session.status_file -ne $expected){throw 'Sessão de captura inválida.'}
    $status=Read-Json ([string]$session.status_file)
    $process=Get-Process -Id ([int]$session.pid) -ErrorAction SilentlyContinue
    $live=$false
    if($process){try{$live=($process.Path -eq (Join-Path $app 'capture-fg\nr-rife.exe')) -and ($process.Path -eq [string]$session.identity.path) -and ($process.StartTime.ToFileTimeUtc() -eq [long]$session.identity.created)}catch{}}
    $script:Ui.RifeStop.IsEnabled=$live
    foreach($name in @('RifeStart','RifePreview','RifeBenchmark','RifeWidth','RifeFps')){$script:Ui[$name].IsEnabled=-not $live}
    if(-not $status){$script:Ui.RifeState.Text=$(if($live){if($pt){'Iniciando captura/modelo...'}else{'Starting capture/model...'}}else{if($pt){'Processo encerrado. Consulte capture-fg\work.'}else{'Process stopped. See capture-fg\work.'}});return}
    if($status.state -eq 'running' -and $live){
        $format=$(if($pt){'{0} | GPU: {1} | RIFE: {2:N1} ms | captura: {3:N1} q/s | apresentação: {4:N1} q/s | gerados: {5} | descartes: {6}'}else{'{0} | GPU: {1} | RIFE: {2:N1} ms | capture: {3:N1} fps | presentation: {4:N1} fps | generated: {5} | dropped: {6}'})
        $script:Ui.RifeState.Text=($format -f $status.mode,$status.gpu,$status.inference_ms,$status.captured_fps,$status.presented_fps,$status.presented_generated,$status.dropped_batches)
    } elseif($status.benchmark -and $status.state -eq 'completed'){
        $format=$(if($pt){'RIFE — {0}: média {1:N1} ms; p95 {2:N1} ms; {3} amostras. Mede inferência, não FPS do jogo.'}else{'RIFE — {0}: mean {1:N1} ms; p95 {2:N1} ms; {3} samples. Inference timing, not game FPS.'})
        $script:Ui.RifeState.Text=($format -f $status.gpu,$status.inference_mean_ms,$status.inference_p95_ms,$status.samples)
    } elseif($status.state -eq 'paused' -and $live){$script:Ui.RifeState.Text=$(if($pt){'Captura pausada. Volte à janela do jogo para retomar.'}else{'Capture paused. Return to the game window to resume.'})
    } elseif($status.state -in @('running','paused','starting') -and -not $live){$script:Ui.RifeState.Text=$(if($pt){'O processo encerrou. Consulte capture-fg\work.'}else{'Process stopped. See capture-fg\work.'})}
    elseif($status.state -eq 'stopped'){$script:Ui.RifeState.Text=$(if($pt){'Captura encerrada. Quadros gerados apresentados: '+$status.presented_generated}else{'Capture stopped. Generated frames presented: '+$status.presented_generated})}
    else{$script:Ui.RifeState.Text=([string]$status.state+': '+[string]$status.message)}
}
$script:Ui.RifeStart.Add_Click({Invoke-RifeAction 'start'})
$script:Ui.RifePreview.Add_Click({Invoke-RifeAction 'preview'})
$script:Ui.RifeBenchmark.Add_Click({Invoke-RifeAction 'benchmark'})
$script:Ui.RifeStop.Add_Click({Invoke-RifeAction 'stop'})
if($SelfTest){
    foreach($name in @('RifeHeading','RifeNote','RifeWidth','RifeFps','RifePreview','RifeStart','RifeStop','RifeBenchmark','RifeState')){
        if(-not $script:Ui[$name]){throw "Missing RIFE control: $name"}
    }
    if([string]$script:Ui.RifeWidth.SelectedItem.Tag -ne '0'){throw 'Native resolution must be the initial RIFE quality reference'}
    $rifeOldLanguage=$script:Language
    try{
        $script:Language='pt';Set-RifeLanguage
        if($script:Ui.RifeStart.Content -ne 'Iniciar RIFE 2×'){throw 'RIFE PT controls missing'}
        $script:Language='en';Set-RifeLanguage
        if($script:Ui.RifeStart.Content -ne 'Start RIFE 2×'){throw 'RIFE EN controls missing'}
    }finally{$script:Language=$rifeOldLanguage;Set-RifeLanguage}
}
if(-not $SelfTest){
    $script:RifeTimer=[Windows.Threading.DispatcherTimer]::new();$script:RifeTimer.Interval=[TimeSpan]::FromMilliseconds(750)
    $script:RifeTimer.Add_Tick({try{Update-RifeStatus}catch{}});$script:RifeTimer.Start()
    $script:Window.Add_Closed({$script:RifeTimer.Stop();try{Invoke-RifeAction 'stop'}catch{}})
}
