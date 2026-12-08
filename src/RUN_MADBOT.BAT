@echo off
setlocal EnableExtensions EnableDelayedExpansion

set "VERSION=1.0"
set "PROJECT=%~dp0.."
for %%I in ("%PROJECT%") do set "PROJECT=%%~fI"
set "SRC=%PROJECT%\src"
set "TEST=%PROJECT%\testing"
set "INPUT=%TEST%\input"
set "ARC_OUT=%TEST%\archives\ARC"
set "ZIP_OUT=%TEST%\archives\ZIP"
set "RESULTS=%TEST%\results"
set "DOSBOX=%PROJECT%\dosbox\DOSBox.exe"

if not exist "%DOSBOX%" set "DOSBOX="
if not defined DOSBOX (
  echo [ERROR] Bundled DOSBox was not found: "%PROJECT%\dosbox\DOSBox.exe"
  echo Restore the bundled DOSBox folder or update the DOSBOX path in this BAT file.
  pause
  exit /b 1
)
if not exist "%SRC%\ARC.EXE" (
  echo [ERROR] ARC.EXE is missing from "%SRC%".
  echo Build src\ARC.ASM with TASM and TLINK first.
  pause
  exit /b 1
)

for %%D in ("%INPUT%" "%ARC_OUT%" "%ZIP_OUT%" "%RESULTS%") do if not exist "%%~D" mkdir "%%~D"

:MENU
cls
echo.
echo  ==============================================
echo             madBot %VERSION% ARCHIVE MANAGER
echo  ==============================================
echo.
echo   [1] Create ARC archive (RLE)
echo   [2] List ARC / ZIP archive
echo   [3] Extract ARC / ZIP archive
echo   [4] Create ZIP archive (Stored)
echo   [5] Show input files
echo   [6] About
 echo  [0] Exit
echo.
set "CHOICE="
set /p "CHOICE= Select: "
if "%CHOICE%"=="0" goto END
if "%CHOICE%"=="1" (set "CMD=A"&set "EXT=ARC"&set "OP=CREATE ARC"&goto ASK_ARCHIVE)
if "%CHOICE%"=="2" (set "CMD=L"&set "OP=LIST ARCHIVE"&goto ASK_ARCHIVE)
if "%CHOICE%"=="3" (set "CMD=X"&set "OP=EXTRACT ARCHIVE"&goto ASK_ARCHIVE)
if "%CHOICE%"=="4" (set "CMD=Z"&set "EXT=ZIP"&set "OP=CREATE ZIP"&goto ASK_ARCHIVE)
if "%CHOICE%"=="5" goto SHOW_FILES
if "%CHOICE%"=="6" goto ABOUT
echo Invalid choice.
pause
goto MENU

:ASK_ARCHIVE
set "FILES="
cls
echo.
echo  %OP%cls
echo.
echo  %OP%
echo  ----------------------------------------------
if /i "!CMD!"=="L" goto ASK_EXISTING
if /i "!CMD!"=="X" goto ASK_EXISTING
set "ARBASE="
set /p "ARBASE= Archive name (1-8 letters/digits/_): "
if not defined ARBASE goto MENU
if /i "!ARBASE:~-4!"==".ARC" set "ARBASE=!ARBASE:~0,-4!"
if /i "!ARBASE:~-4!"==".ZIP" set "ARBASE=!ARBASE:~0,-4!"
if not "!ARBASE:~8,1!"=="" goto BAD_ARCHIVE
echo(!ARBASE!| findstr /r /x "[A-Za-z0-9_][A-Za-z0-9_]*" >nul
if errorlevel 1 goto BAD_ARCHIVE
set "AR=!ARBASE!.!EXT!"
if /i "!CMD!"=="A" set "OUT_DIR=%ARC_OUT%"
if /i "!CMD!"=="Z" set "OUT_DIR=%ZIP_OUT%"
if exist "!OUT_DIR!\!AR!" (
  echo [ERROR] Archive already exists. The Assembly engine will not overwrite it.
  pause
  goto MENU
)
goto SELECT_FILES

:ASK_EXISTING
set "AR="
set /p "AR= Archive filename (e.g. SAMPLE.ARC or SAMPLE.ZIP): "
if not defined AR goto MENU
if /i not "!AR:~-4!"==".ARC" if /i not "!AR:~-4!"==".ZIP" goto BAD_ARCHIVE
set "ARBASE=!AR:~0,-4!"
if not defined ARBASE goto BAD_ARCHIVE
if not "!ARBASE:~8,1!"=="" goto BAD_ARCHIVE
echo(!ARBASE!| findstr /r /x "[A-Za-z0-9_][A-Za-z0-9_]*" >nul
if errorlevel 1 goto BAD_ARCHIVE
if /i "!AR:~-4!"==".ARC" (set "OUT_DIR=%ARC_OUT%") else (set "OUT_DIR=%ZIP_OUT%")
if not exist "!OUT_DIR!\!AR!" (
  echo [ERROR] Archive not found: "!OUT_DIR!\!AR!"
  pause
  goto MENU
)
goto RUN_OPERATION

:BAD_ARCHIVE
echo [ERROR] Invalid archive name. Use DOS 8.3 names (max 8 characters).
pause
goto MENU

:SELECT_FILES
cls
echo.
echo  Select input files for !AR!
echo  ----------------------------------------------
set /a COUNT=0
for /f "delims=" %%F in ('dir /b /a-d "%INPUT%\*.TXT" 2^>nul') do (
  set /a COUNT+=1
  set "FILE_!COUNT!=%%F"
  echo   !COUNT! - %%F
)
if !COUNT! EQU 0 (
  echo [ERROR] No TXT files found in "%INPUT%".
  pause
  goto MENU
)
echo.
echo Enter file numbers separated by spaces (maximum 14).
set "SEL="
set /p "SEL= Selection: "
if not defined SEL goto MENU
set "FILES="
set /a PICKCOUNT=0
set "INVALID=0"
for %%I in (!SEL!) do call :ADD_PICK %%I
if "!INVALID!"=="1" (
  echo [ERROR] Invalid selection, duplicate, or unsupported input file.
  pause
  goto MENU
)
if !PICKCOUNT! GTR 14 (
  echo [ERROR] The Assembly engine accepts at most 14 files per command.
  pause
  goto MENU
)
if not defined FILES goto MENU
goto RUN_OPERATION

:ADD_PICK
set "PICK="
for /f "delims=0123456789" %%A in ("%~1") do set "INVALID=1"
if "%~1"=="" set "INVALID=1"
call set "PICK=%%FILE_%~1%%"
if not defined PICK (set "INVALID=1"&exit /b)
for %%F in ("!PICK!") do set "BASE=%%~nF"&set "FEXT=%%~xF"&set "SIZE=%%~zF"
if not "!BASE:~8,1!"=="" (set "INVALID=1"&exit /b)
if /i not "!FEXT!"==".TXT" (set "INVALID=1"&exit /b)
echo(!PICK!| findstr /r /x "[A-Za-z0-9_-][A-Za-z0-9_-]*\.TXT" >nul
if errorlevel 1 (set "INVALID=1"&exit /b)
if !SIZE! GTR 18000 (set "INVALID=1"&exit /b)
for %%F in (!FILES!) do if /i "%%F"=="!PICK!" (set "INVALID=1"&exit /b)
set /a PICKCOUNT+=1
set "FILES=!FILES! !PICK!"
exit /b

:RUN_OPERATION
cls
echo.
echo  ==============================================
echo  !OP! : !AR!
echo  ==============================================

:: Use a unique, space-free staging directory. Never erase a shared folder.
set "DOS_STAGE=%SystemDrive%\MADBOT_!RANDOM!_!RANDOM!"
if exist "!DOS_STAGE!" set "DOS_STAGE=%SystemDrive%\MADBOT_!RANDOM!_!RANDOM!"
mkdir "!DOS_STAGE!" 2>nul
if not exist "!DOS_STAGE!" (
  echo [ERROR] Cannot create temporary DOSBox staging directory.
  pause
  goto MENU
)
copy "%SRC%\ARC.EXE" "!DOS_STAGE!\ARC.EXE" /Y >nul
if errorlevel 1 goto STAGE_ERROR
if /i "!CMD!"=="A" goto STAGE_INPUTS
if /i "!CMD!"=="Z" goto STAGE_INPUTS
copy "!OUT_DIR!\!AR!" "!DOS_STAGE!\!AR!" /Y >nul
if errorlevel 1 goto STAGE_ERROR
goto START_DOSBOX

:STAGE_INPUTS
for %%F in (!FILES!) do (
  copy "%INPUT%\%%F" "!DOS_STAGE!\%%F" /Y >nul
  if errorlevel 1 goto STAGE_ERROR
)
goto START_DOSBOX

:START_DOSBOX
echo Starting DOSBox. Its window shows the Assembly engine output.
"%DOSBOX%" -userconf -c "mount c !DOS_STAGE!" -c "c:" -c "ARC !CMD! !AR! !FILES!" -c "pause"
if errorlevel 1 echo [WARNING] DOSBox returned a non-zero status.

if /i "!CMD!"=="A" goto SAVE_ARC
if /i "!CMD!"=="Z" goto SAVE_ZIP
if /i "!CMD!"=="X" goto SAVE_EXTRACTED
goto CLEANUP

:SAVE_ARC
if not exist "!DOS_STAGE!\!AR!" (
  echo [ERROR] Assembly did not create !AR!.
  goto CLEANUP
)
copy "!DOS_STAGE!\!AR!" "%ARC_OUT%\!AR!" /Y >nul
if errorlevel 1 echo [ERROR] Could not save ARC archive.
if not errorlevel 1 echo [SUCCESS] Saved "%ARC_OUT%\!AR!".
goto CLEANUP

:SAVE_ZIP
if not exist "!DOS_STAGE!\!AR!" (
  echo [ERROR] Assembly did not create !AR!.
  goto CLEANUP
)
copy "!DOS_STAGE!\!AR!" "%ZIP_OUT%\!AR!" /Y >nul
if errorlevel 1 echo [ERROR] Could not save ZIP archive.
if not errorlevel 1 echo [SUCCESS] Saved "%ZIP_OUT%\!AR!".
goto CLEANUP

:SAVE_EXTRACTED
set /a SAVED=0
for %%F in ("!DOS_STAGE!\*.TXT") do if exist "%%~fF" (
  if exist "%RESULTS%\%%~nxF" (
    echo [SKIP] %%~nxF already exists in Results; Assembly did not overwrite it.
  ) else (
    copy "%%~fF" "%RESULTS%\%%~nxF" >nul
    if not errorlevel 1 set /a SAVED+=1
  )
)
echo [INFO] Copied !SAVED! extracted TXT file(s) to Results.
goto CLEANUP

:STAGE_ERROR
echo [ERROR] Could not prepare DOSBox files. Check disk space and permissions.

:CLEANUP
rd /s /q "!DOS_STAGE!" 2>nul
echo.
echo Operation finished.
pause
goto MENU

:SHOW_FILES
cls
echo.
echo Input files in "%INPUT%":
echo ----------------------------------------------
dir /b /a-d "%INPUT%\*.TXT" 2>nul
if errorlevel 1 echo No TXT files found.
echo.
pause
goto MENU

:ABOUT
cls
echo madBot %VERSION%
echo.
echo ARC: custom ARC1 format with RLE compression.
echo ZIP: standard ZIP Stored format (no DEFLATE).
echo Archive creation, listing, extraction and CRC work are performed by 8086 Assembly.
echo Python is not required by this BAT launcher.
echo DOSBox runs the 8086 executable.
echo.
pause
goto MENU

:END
endlocal
exit /b 0
