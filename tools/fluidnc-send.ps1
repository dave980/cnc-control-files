<#
.SYNOPSIS
    Send one command to FluidNC over its Telnet channel and print the reply.

.EXAMPLE
    .\tools\fluidnc-send.ps1 '?'
    .\tools\fluidnc-send.ps1 '$Telnet/Enable'
    .\tools\fluidnc-send.ps1 '$H'
    .\tools\fluidnc-send.ps1 -Command '!' -Quiet

.NOTES
    Why Telnet and not the HTTP /command endpoint: FluidNC's web server only
    executes commands beginning "[ESP" or "$/" (WebUIServer.cpp,
    _handle_web_command). Everything else -- $H, $J=, $LocalFS/Run=, ? -- is
    handed to WSChannels::runGCode, which needs a websocket belonging to the
    caller's own session. curl has none, so those are answered 500 "WebSocket
    dead" and discarded. Telnet is a full Channel and takes all of them.

    Raw TCP on purpose. TelnetClient does no IAC negotiation, so a real telnet
    client's negotiation bytes would arrive as garbage gcode.

    Replies are flushed from TelnetClient::handle(), which runs periodically,
    so this stays connected and keeps reading until the line goes quiet.
#>
param(
    [Parameter(Mandatory = $true, Position = 0)][string]$Command,
    [string]$Board  = '192.168.0.23',
    [int]$Port      = 23,
    [int]$WaitMs    = 1500,
    [switch]$Quiet
)

# Realtime characters are consumed the instant they arrive and must NOT have a
# newline appended -- the newline would be parsed as a separate empty line.
# Everything else is a command line and needs one.
$realtime = @('?', '!', '~')

$client = New-Object System.Net.Sockets.TcpClient
try {
    $connect = $client.BeginConnect($Board, $Port, $null, $null)
    if (-not $connect.AsyncWaitHandle.WaitOne(3000)) {
        throw "no answer from ${Board}:${Port} within 3 s"
    }
    $client.EndConnect($connect)
} catch {
    Write-Host "Cannot reach ${Board}:${Port} - $($_.Exception.Message)"
    Write-Host ""
    Write-Host "Check in the WebUI console (which has a websocket session, so"
    Write-Host "these work there even though they do not over HTTP):"
    Write-Host '    $Telnet/Enable      should be ON'
    Write-Host '    $Telnet/Port        should be 23'
    exit 1
}

try {
    $stream = $client.GetStream()
    $bytes  = if ($realtime -contains $Command) {
        [System.Text.Encoding]::ASCII.GetBytes($Command)
    } else {
        [System.Text.Encoding]::ASCII.GetBytes($Command + "`n")
    }
    $stream.Write($bytes, 0, $bytes.Length)
    $stream.Flush()

    # Read until the line has been quiet for 300 ms, or WaitMs total.
    $reply    = New-Object System.Text.StringBuilder
    $buffer   = New-Object byte[] 4096
    $deadline = [DateTime]::UtcNow.AddMilliseconds($WaitMs)
    $lastData = [DateTime]::UtcNow
    while ([DateTime]::UtcNow -lt $deadline) {
        if ($stream.DataAvailable) {
            $n = $stream.Read($buffer, 0, $buffer.Length)
            if ($n -gt 0) {
                [void]$reply.Append([System.Text.Encoding]::ASCII.GetString($buffer, 0, $n))
                $lastData = [DateTime]::UtcNow
            }
        } else {
            if (($reply.Length -gt 0) -and
                (([DateTime]::UtcNow - $lastData).TotalMilliseconds -gt 300)) {
                break
            }
            Start-Sleep -Milliseconds 50
        }
    }
} finally {
    $client.Close()
}

if (-not $Quiet) {
    $text = $reply.ToString().Trim()
    if ($text) {
        Write-Host $text
    } else {
        Write-Host "connected to ${Board}:${Port}, sent '$Command', nothing came back in $WaitMs ms."
        Write-Host "A connection that opens but never replies usually means the port is"
        Write-Host "serving something else, or the command produced no output."
    }
}
