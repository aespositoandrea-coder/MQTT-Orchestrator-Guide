# start_broker.ps1 - starts the local MQTT broker (Mosquitto) ONLY if it is not running yet, then returns.
# Used by serve.py on Windows. The broker is shared by the lines: a second line, or a second run, finds it running.
# The ports are the ones of the lines "listener" of mosquitto.conf in this folder.
# Stop it with: Stop-Process -Name mosquitto

$exe  = "C:\Program Files\mosquitto\mosquitto.exe"
$conf = (Resolve-Path (Join-Path $PSScriptRoot "mosquitto.conf")).Path

# --- is something listening on a local port?
function PortOpen([int]$port) {
    try { $c = New-Object Net.Sockets.TcpClient; $c.Connect("127.0.0.1", $port); $c.Close(); return $true }
    catch { return $false }
}

# --- the ports of the broker, and are they all open?
$ports = @(Select-String -Path $conf -Pattern '^\s*listener\s+(\d+)' | ForEach-Object { [int]$_.Matches[0].Groups[1].Value })
function AllOpen {
    foreach ($port in $ports) { if (-not (PortOpen $port)) { return $false } }
    return $true
}

# --- already running: nothing to do
if (AllOpen) {
    Write-Host "MQTT broker already running (ports $ports)"
    exit 0
}

# --- start Mosquitto as an independent process (it keeps running when serve.py ends)
$cmd = '"' + $exe + '" -c "' + $conf + '"'
Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{ CommandLine = $cmd; CurrentDirectory = (Split-Path $conf) } | Out-Null

# --- wait until all the ports answer (at most 10 s)
for ($i = 0; $i -lt 50; $i++) {
    if (AllOpen) {
        Write-Host "MQTT broker started (ports $ports)"
        exit 0
    }
    Start-Sleep -Milliseconds 200
}
Write-Host "The MQTT broker did not start. Check it by hand: & '$exe' -c '$conf' -v"
exit 1
