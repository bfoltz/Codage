@echo off
echo [INFO] Nettoyage des dossiers pythontex-files-*
echo [INFO] Racine de recherche : Codage\LaTeX
echo.

:: Dossier racine du script (Codage)
set ROOTDIR=%~dp0

:: Dossier LaTeX
set LATEXDIR=%ROOTDIR%LaTeX

if not exist "%LATEXDIR%" (
    echo [ERREUR] Dossier LaTeX introuvable :
    echo %LATEXDIR%
    exit /b 1
)

echo [INFO] Recherche des dossiers pythontex-files-* ...
echo.

set COUNT=0

for /d /r "%LATEXDIR%" %%D in (pythontex-files-*) do (
    echo [SUPPRESSION] %%D
    rmdir /s /q "%%D"
    set /a COUNT+=1
)

echo.
if %COUNT%==0 (
    echo [INFO] Aucun dossier pythontex-files-* trouvé.
) else (
    echo [INFO] %COUNT% dossier(s) pythontex-files-* supprimé(s).
)

echo.
echo FIN.