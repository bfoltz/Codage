@echo off
chcp 65001 >nul
setlocal

set "TARGET=%~1"

:: Si aucun fichier n'est passe en argument, ouvre l'explorateur Windows
if "%TARGET%"=="" (
    echo Selectionnez le fichier .tex dans la fenetre...
    for /f "usebackq delims=" %%I in (`powershell -NoProfile -Command "Add-Type -AssemblyName System.Windows.Forms; $f = New-Object System.Windows.Forms.OpenFileDialog; $f.InitialDirectory = '%~dp0'; $f.Filter = 'Fichiers LaTeX (*.tex)|*.tex'; if ($f.ShowDialog() -eq 'OK') { $f.FileName }"`) do set "TARGET=%%I"
)

:: Si l'utilisateur a annule la selection
if "%TARGET%"=="" (
    echo Aucun fichier selectionne. Annulation.
    exit /b 1
)

if not exist "%TARGET%" (
    echo ERREUR : Le fichier "%TARGET%" est introuvable.
    pause
    exit /b 1
)

for %%I in ("%TARGET%") do (
    set "TEXDIR=%%~dpI"
    set "NAME=%%~nI"
)

cd /d "%TEXDIR%"

echo === Compilation SANS correction : %NAME%.tex ===
latexmk -lualatex -f -jobname="%NAME%" "%NAME%.tex"

echo.
echo === Compilation AVEC correction : %NAME%_correction.pdf ===
latexmk -lualatex -f -jobname="%NAME%_correction" -usepretex="\def\correctionmode{1}" "%NAME%.tex"

echo.
echo === Nettoyage ===
latexmk -c -jobname="%NAME%" "%NAME%.tex" >nul 2>&1
latexmk -c -jobname="%NAME%_correction" "%NAME%.tex" >nul 2>&1
del /q "%NAME%.synctex.gz" "%NAME%_correction.synctex.gz" 2>nul

echo.
echo FIN : "%NAME%.pdf" et "%NAME%_correction.pdf" generes.