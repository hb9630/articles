@echo off
rem =====================================================
rem  lianjia scraper launcher (default city: bj = Beijing)
rem  change bj below to: sh / gz / sz / tj / cd / wh / hz ...
rem =====================================================
cd /d "%~dp0"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0lianjia.ps1" -City bj %*
pause