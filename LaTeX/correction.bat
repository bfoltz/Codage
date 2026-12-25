@echo off
set TEXFILE=%~1

if "%TEXFILE%"=="" (
    echo Usage: .\correction.bat chemin\fichier.tex
    exit /b 1
)

:: Récupère le chemin absolu du fichier .tex
set ABSOLUTE_TEXFILE=%~f1
:: Récupère le dossier parent du fichier .tex
for %%I in ("%ABSOLUTE_TEXFILE%") do set TEXDIR=%%~dpI
:: Récupère le nom du fichier sans extension
for %%I in ("%ABSOLUTE_TEXFILE%") do set NAME=%%~nI
:: Se déplacer dans le répertoire du fichier .tex
cd /d "%TEXDIR%"

echo === Compilation SANS correction ===
latexmk -lualatex -f -jobname="%NAME%" "%NAME%.tex"

echo.
echo === Compilation AVEC correction ===
(
    echo \def\correctionmode{1}
    type "%NAME%.tex"
) > "%NAME%_correction.tex"
latexmk -lualatex -f -jobname=%NAME%_correction "%NAME%_correction.tex"

echo.
echo === Nettoyage ===
del /q "%TEXDIR%*.aux" "%TEXDIR%*.log" "%TEXDIR%*.synctex.gz" "%TEXDIR%*.fls" "%TEXDIR%*.fdb_latexmk" 2>nul
del /q "%TEXDIR%%NAME%_correction.tex" 2>nul

echo FIN.