Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$script:A13Credentials = @{}
# Guide-derived client with request pairing and interactive lab credentials.
# Credentials are never written to client.jsonl. curl.exe -u can still expose them
# in process command lines: retain raw Sysmon/process evidence privately.
function Set-A13LabCredential {
    param([ValidateSet('testerA','testerB')][string]$Actor)
    $credential=Get-Credential -UserName $Actor -Message "HTTP Basic Auth for the isolated A13 lab"
    if ($null -eq $credential -or $credential.UserName -ne $Actor) { throw 'The HTTP actor must match the requested lab actor.' }
    $script:A13Credentials[$Actor]=$credential
}
function Get-A13CredentialArgument {
    param([ValidateSet('testerA','testerB')][string]$Actor)
    if (-not $script:A13Credentials.ContainsKey($Actor)) { Set-A13LabCredential -Actor $Actor }
    return $Actor+':'+$script:A13Credentials[$Actor].GetNetworkCredential().Password
}

function Assert-A13Win {
    if (-not (Get-NetIPAddress -AddressFamily IPv4 | Where-Object IPAddress -eq '192.168.10.10')) {
        throw 'Run only on the Windows VM at 192.168.10.10; the administration host is outside the test scope.'
    }
}
function Start-A13Client([string]$Run) {
    Assert-A13Win
    if ($Run -notmatch '^[A-Za-z0-9_-]{3,70}$') { throw 'Run ID invalid' }
    $script:A13Run=$Run
    $script:A13Dir=Join-Path 'C:\A13_LAB\evidence' $Run
    New-Item -ItemType Directory -Force $script:A13Dir | Out-Null
    Write-Output "CLIENT_READY $Run $script:A13Dir"
}
function Write-A13Client($Item) {
    $Item['utc']=[DateTime]::UtcNow.ToString('o')
    $Item['run_id']=$script:A13Run
    $identity=[Security.Principal.WindowsIdentity]::GetCurrent()
    $Item['windows_user']=$identity.Name
    $Item['windows_sid']=$identity.User.Value
    ($Item | ConvertTo-Json -Compress -Depth 6) |
        Out-File (Join-Path $script:A13Dir 'client.jsonl') -Append -Encoding utf8
}
function Invoke-A13Http {
    param([string]$Path='/health',[string]$Actor='', [string]$Value='', [string]$Marker='', [string]$HostName='dmz.a13.test')
    Assert-A13Win
    if (-not $Path.StartsWith('/') -or $Path.Contains("`r") -or $Path.Contains("`n")) { throw 'Bad path' }
    if ($HostName -notin @('dmz.a13.test','192.168.20.10')) { throw 'Host outside lab' }
    $url='http://192.168.20.10'+$Path
    $out=Join-Path $script:A13Dir ('http-'+[Guid]::NewGuid().ToString('N')+'.json')
    $argsCurl=@('--noproxy','*','--silent','--show-error','--connect-timeout','3','--max-time','8',
        '--http1.1','-H','Connection: close','-H',("Host: "+$HostName),'-o',$out,'-w','%{http_code}')
    $requestId=[Guid]::NewGuid().ToString('N')
    $argsCurl+=@('-H',('X-A13-Request-ID: '+$requestId))
    if ($Actor) {
        if ($Actor -notin @('testerA','testerB')) { throw 'Unknown lab actor' }
        $argsCurl+=@('-u',(Get-A13CredentialArgument -Actor $Actor))
    }
    if ($Marker) { $argsCurl+=@('-H',('X-A13-Campaign: '+$Marker)) }
    if ($Value) {
        $body=Join-Path $script:A13Dir 'request.json'
        $json=@{value=$Value} | ConvertTo-Json -Compress
        [IO.File]::WriteAllText($body,$json,([Text.UTF8Encoding]::new($false)))
        $argsCurl+=@('-H','Content-Type: application/json','--data-binary',('@'+$body))
    }
    $code=& curl.exe @argsCurl $url
    $exit=$LASTEXITCODE
    Write-A13Client @{kind='http';path=$Path;actor=$Actor;request_id=$requestId;status=[string]$code;exit=$exit;body_file=$out}
    Write-Output "HTTP=$code CURL_EXIT=$exit PATH=$Path"
    if (Test-Path $out) { Get-Content $out }
}
function Test-A13Ports {
    param([int[]]$Ports=@(21,23,25,110,139,445,8081,8443),[int]$PauseMs=200)
    Assert-A13Win
    if ($Ports.Count -gt 30 -or $PauseMs -lt 100 -or $PauseMs -gt 15000) { throw 'Rate/scope limit' }
    foreach ($port in $Ports) {
        if ($port -lt 1 -or $port -gt 10000) { throw 'Port outside bounded lab set' }
        $c=New-Object Net.Sockets.TcpClient
        $ok=$false
        try {
            $task=$c.ConnectAsync('192.168.20.10',$port)
            try { $done=$task.Wait(1200) } catch { $done=$false }
            $ok=$done -and $c.Connected
        } finally { $c.Dispose() }
        Write-A13Client @{kind='port';port=$port;connected=[bool]$ok}
        Write-Output "PORT=$port CONNECTED=$ok"
        Start-Sleep -Milliseconds $PauseMs
    }
}
function Invoke-A13Dns {
    param([Parameter(Mandatory=$true)][string]$Name,[ValidateSet('A','AAAA','TXT')][string]$Type='A')
    Assert-A13Win
    if ($Name.Length -gt 253 -or $Name -notmatch '^[a-zA-Z0-9.-]+$' -or -not $Name.EndsWith('.a13.test')) { throw 'Zone/scope rejected' }
    $id=Get-Random -Minimum 0 -Maximum 65536
    $list=New-Object 'System.Collections.Generic.List[byte]'
    foreach ($b in @([byte]($id -shr 8),[byte]($id -band 255),1,0,0,1,0,0,0,0,0,0)) { $list.Add([byte]$b) }
    foreach ($label in $Name.Split('.')) {
        if ($label.Length -lt 1 -or $label.Length -gt 63) { throw 'DNS label length' }
        $list.Add([byte]$label.Length)
        $list.AddRange([Text.Encoding]::ASCII.GetBytes($label))
    }
    $qt=@{A=1;AAAA=28;TXT=16}[$Type]
    $list.AddRange([byte[]]@(0,0,$qt,0,1))
    $udp=New-Object Net.Sockets.UdpClient
    $udp.Client.ReceiveTimeout=2000
    $ok=$false; $rcode=$null; $errorText=''
    try {
        $udp.Connect('192.168.20.10',53)
        [void]$udp.Send($list.ToArray(),$list.Count)
        $peer=New-Object Net.IPEndPoint([Net.IPAddress]::Any,0)
        $reply=$udp.Receive([ref]$peer)
        $ok=$reply.Length -ge 12 -and $reply[0] -eq ($id -shr 8) -and $reply[1] -eq ($id -band 255)
        if ($ok) { $rcode=$reply[3] -band 15 }
    } catch { $errorText=$_.Exception.Message } finally { $udp.Dispose() }
    Write-A13Client @{kind='dns';name=$Name;qtype=$Type;reply=$ok;rcode=$rcode;error=$errorText}
    Write-Output "DNS_REPLY=$ok RCODE=$rcode NAME=$Name"
}
function ConvertTo-A13Base32([byte[]]$Bytes) {
    $alphabet='abcdefghijklmnopqrstuvwxyz234567'; $buffer=0; $bits=0
    $sb=New-Object Text.StringBuilder
    foreach ($b in $Bytes) {
        $buffer=($buffer -shl 8) -bor [int]$b; $bits+=8
        while ($bits -ge 5) {
            $bits-=5; [void]$sb.Append($alphabet[($buffer -shr $bits) -band 31])
        }
        $buffer=$buffer -band ((1 -shl $bits)-1)
    }
    if ($bits -gt 0) { [void]$sb.Append($alphabet[($buffer -shl (5-$bits)) -band 31]) }
    return $sb.ToString()
}
function Send-A13SyntheticDns {
    param([int]$PauseMs=500,[int]$ChunkSize=50)
    if ($PauseMs -lt 250 -or $PauseMs -gt 15000 -or $ChunkSize -lt 12 -or $ChunkSize -gt 50) { throw 'Rate/chunk limit' }
    $token=[Guid]::NewGuid().ToString('N').Substring(0,8)
    $payload=New-Object byte[] 2048
    $rng=New-Object System.Random -ArgumentList 130013
    $rng.NextBytes($payload) # synthetic bytes only; never reads files or credentials
    $encoded=ConvertTo-A13Base32 $payload
    $hash=[Security.Cryptography.SHA256]::Create()
    try { $sha=([BitConverter]::ToString($hash.ComputeHash($payload))).Replace('-','').ToLowerInvariant() } finally { $hash.Dispose() }
    $count=[int][Math]::Ceiling($encoded.Length/[double]$ChunkSize)
    for ($i=0;$i -lt $count;$i++) {
        $part=$encoded.Substring($i*$ChunkSize,[Math]::Min($ChunkSize,$encoded.Length-$i*$ChunkSize))
        $name=('r{0}.{1:d3}.{2}.a13.test' -f $token,$i,$part)
        Invoke-A13Dns -Name $name
        Start-Sleep -Milliseconds $PauseMs
    }
    $meta=@{token=$token;fragments=$count;sha256=$sha;synthetic_bytes=$payload.Length}
    $meta | ConvertTo-Json | Out-File (Join-Path $script:A13Dir 'dns-payload.json') -Encoding utf8
    Write-Output ("RECEIVER_ARGS --token {0} --fragments {1} --sha {2}" -f $token,$count,$sha)
}
function Send-A13CvMarker {
    param([ValidateSet('mismatch','normal')][string]$Kind='mismatch',
        [ValidateSet('testerA','testerB')][string]$Actor='testerA')
    Assert-A13Win
    if ($Kind -eq 'mismatch') { $text='MZ-A13-SIMULATION-NOT-PE-%PDF-1.5' }
    else { $text='%PDF-1.5-A13-SIMULATION-NOT-A-REAL-PDF' }
    $body=Join-Path $script:A13Dir ('cv-'+$Kind+'-marker.bin')
    [IO.File]::WriteAllBytes($body,[Text.Encoding]::ASCII.GetBytes($text))
    $out=Join-Path $script:A13Dir ('upload-'+[Guid]::NewGuid().ToString('N')+'.json')
    $argsCv=@('--noproxy','*','--silent','--show-error','--connect-timeout','3',
        '--max-time','8','--http1.1','-H','Connection: close','-H','Host: dmz.a13.test',
        '-H','X-A13-Filename: cv.pdf','-H','Content-Type: application/pdf',
        '--data-binary',('@'+$body),'-o',$out,'-w','%{http_code}')
    $requestId=[Guid]::NewGuid().ToString('N')
    $argsCv+=@('-u',(Get-A13CredentialArgument -Actor $Actor),'-H',('X-A13-Request-ID: '+$requestId))
    $code=& curl.exe @argsCv 'http://192.168.20.10/lab/cv-upload'
    $exit=$LASTEXITCODE
    Write-A13Client @{kind='http';path='/lab/cv-upload';method='POST';actor=$Actor;request_id=$requestId;status=[string]$code;
        exit=$exit;body_file=$out;fixture=$Kind}
    Write-Output "UPLOAD_MARKER KIND=$Kind HTTP=$code CURL_EXIT=$exit"
    if (Test-Path $out) { Get-Content $out }
}
function Send-A13Beacon {
    param([string]$Path='/lab/beacon',[int]$Count=12,[double]$Interval=4,[double]$Jitter=0,
        [ValidateSet('testerA','testerB')][string]$Actor='testerB')
    if ($Count -lt 2 -or $Count -gt 60 -or $Interval -lt 2 -or $Jitter -lt 0 -or $Jitter -gt .9) { throw 'Rate/count limit' }
    for ($i=0;$i -lt $Count;$i++) {
        Invoke-A13Http -Path $Path -Actor $Actor
        if ($i -lt $Count-1) {
            $factor=1 + $Jitter*((Get-Random -Minimum -1000 -Maximum 1001)/1000.0)
            Start-Sleep -Milliseconds ([int](1000*$Interval*$factor))
        }
    }
}
function Send-A13Normal {
    param([int]$Seconds=300)
    if ($Seconds -lt 60 -or $Seconds -gt 1800) { throw 'Duration 60..1800' }
    $until=[DateTime]::UtcNow.AddSeconds($Seconds); $i=0
    while ([DateTime]::UtcNow -lt $until) {
        Invoke-A13Http -Path (@('/','/health','/api/records/1')[$i % 3]) -Actor 'testerA'
        Invoke-A13Dns -Name ('web{0}.a13.test' -f ($i % 8))
        if ($i % 5 -eq 0) { Invoke-A13Http -Path '/health' }
        $i++; Start-Sleep -Seconds (Get-Random -Minimum 2 -Maximum 7)
    }
}
