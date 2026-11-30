try {
    $scriptPath = 'C:\Users\Administrator\Documents\app_share'
    Set-Location $scriptPath

    # Optioneel: pad naar python als python niet in PATH staat
    # $python = 'C:\Users\Administrator\AppData\Local\Programs\Python\Python310\python.exe'
    $python = 'python'  # laat staan als python in PATH is

    Write-Host "Start server.py in $scriptPath ..."
    & $python .\server.py

    Write-Host "server.py is gestopt (exit code $LASTEXITCODE)."
}
catch {
    Write-Host "Fout opgetreden:"
    Write-Host $_.Exception.Message
    Write-Host $_.Exception.StackTrace
}
finally {
    Read-Host -Prompt "Druk op Enter om dit venster te sluiten"
}
