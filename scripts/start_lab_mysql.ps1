# Start the lab MySQL instance on port 3307 (independent of the 3306 service).
$home2 = "D:\MySQL\MySQL Server 8.0"
$base = "D:\mysql-lab3"

if (Get-NetTCPConnection -State Listen -LocalPort 3307 -ErrorAction SilentlyContinue) {
    Write-Host "MySQL lab instance is already listening on 3307."
    exit 0
}

$argLine = '--basedir="' + $home2 + '" --datadir="' + $base + '\data" --port=3307 --bind-address=127.0.0.1 --mysqlx=0 --log-error="' + $base + '\mysql.log" --pid-file="' + $base + '\mysqld.pid"'
Start-Process -FilePath "$home2\bin\mysqld.exe" -ArgumentList $argLine -WindowStyle Hidden | Out-Null

for ($i = 0; $i -lt 40; $i++) {
    Start-Sleep -Milliseconds 500
    if (Get-NetTCPConnection -State Listen -LocalPort 3307 -ErrorAction SilentlyContinue) {
        Write-Host "MySQL lab instance started on 127.0.0.1:3307."
        exit 0
    }
}
Write-Error "Failed to start MySQL lab instance. See $base\mysql.log"
