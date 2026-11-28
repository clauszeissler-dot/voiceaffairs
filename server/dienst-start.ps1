# VoiceAffAIrs-Dienst (A-033/A-034): zwei whisper-server (Diktat 8178, Mitschnitt 8179) und Vorschaltdienst 8180.
# Alles nur auf 127.0.0.1; erreichbar ausschließlich über tailscale serve. Startet abgestürzte Teile nach 5 s neu.
$D   = 'C:\MiniPC-Tools\voiceaffairs-dienst'
$bin = 'C:\MiniPC-Tools\whisper.cpp\build\bin\Release\whisper-server.exe'
$m   = 'C:\MiniPC-Tools\models\ggml-large-v3-turbo.bin'
$py  = 'C:\Users\KI AffAIrs\AppData\Local\Programs\Python\Python312\python.exe'
function W($port){ @('-m',$m,'--host','127.0.0.1','--port',"$port",'-l','auto','-mc','0','-t','8','--inference-path','/v1/audio/transcriptions') }
$teile = @(
  @{ n='diktat';     exe=$bin; a=(W 8178) },
  @{ n='mitschnitt'; exe=$bin; a=(W 8179) },
  @{ n='proxy';      exe=$py;  a=@('-E','-s',"$D\va_proxy.py",'--port','8180'); log="$D\proxy.log"; err="$D\proxy.err.log" }
)
$p = @{}
while ($true) {
  foreach ($t in $teile) {
    if (-not $p[$t.n] -or $p[$t.n].HasExited) {
      if ($t.log) { $p[$t.n] = Start-Process $t.exe -ArgumentList $t.a -WorkingDirectory $D -WindowStyle Hidden -PassThru -RedirectStandardOutput $t.log -RedirectStandardError $t.err }
      else        { $p[$t.n] = Start-Process $t.exe -ArgumentList $t.a -WorkingDirectory $D -WindowStyle Hidden -PassThru }
    }
  }
  Start-Sleep 5
}
