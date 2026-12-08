@echo off
rem Prints the path of a bash interpreter, or exits 1 when there is none.
rem The launchers (trading-engine, ml4t-ref) are bash scripts; on Windows only
rem Git for Windows ships one, so it is the only requirement this needs to find.
setlocal enabledelayedexpansion

set "BASH="
for %%B in (bash.exe) do if not "%%~$PATH:B"=="" set "BASH=%%~$PATH:B"

if not defined BASH if exist "%ProgramFiles%\Git\bin\bash.exe" set "BASH=%ProgramFiles%\Git\bin\bash.exe"
if not defined BASH if exist "%ProgramFiles%\Git\usr\bin\bash.exe" set "BASH=%ProgramFiles%\Git\usr\bin\bash.exe"
if not defined BASH if exist "%ProgramFiles(x86)%\Git\bin\bash.exe" set "BASH=%ProgramFiles(x86)%\Git\bin\bash.exe"
if not defined BASH if exist "%LocalAppData%\Programs\Git\bin\bash.exe" set "BASH=%LocalAppData%\Programs\Git\bin\bash.exe"

if not defined BASH (
  echo trading: no bash interpreter found. Install Git for Windows or add bash to PATH. 1>&2
  exit /b 1
)

echo %BASH%
exit /b 0
