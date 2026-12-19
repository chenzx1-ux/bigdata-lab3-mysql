# Stop the lab MySQL instance on port 3307.
$mysqladmin = "D:\MySQL\MySQL Server 8.0\bin\mysqladmin.exe"
& $mysqladmin --host=127.0.0.1 --port=3307 --user=root shutdown
Write-Host "MySQL lab instance on 3307 stopped."
