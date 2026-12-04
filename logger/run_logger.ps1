# Restarts the quote logger if it stops. Put this file in the same folder as kalshi_quote_logger_v3_2.py and run it from PowerShell: .\run_logger.ps1
# Default = the capture week: every open mention event is logged (up to the cap), and the twelve series of the study are always included.
# After the capture test passes (plan version 3), restart with the opening of the sample window: .\run_logger.ps1 -After 2026-12-03T00:00:00Z -Out quote_log_sample -MaxEvents 600
param([string]$After = "2020-01-01T00:00:00Z", [string]$Out = "quote_log_capture", [int]$MaxEvents = 150)
Set-Location $PSScriptRoot
while ($true) {
    py kalshi_quote_logger_v3_2.py --after $After --max-events $MaxEvents --always "KXTRUMPMENTION,KXFEDMENTION,KXHEARINGMENTION,KXSECPRESSMENTION,KXVANCEMENTION,KXWCMENTION,KXMLBMENTION,KXNFLMENTION,KXMAMDANIMENTION,KXPOLITICSMENTION,KXFOXNEWSMENTION,KXBERNIEMENTION,KXMENTION" --out $Out
    Start-Sleep -Seconds 30
}
