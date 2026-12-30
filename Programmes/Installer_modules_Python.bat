@echo off
chcp 65001 > nul
title Installation universelle des modules Python
setlocal

set VENV_DIR=D:\Codage\stable.venv

echo ==========================================
echo     INSTALLATION DES MODULES PYTHON
echo ==========================================
echo.

echo [1/6] Detection de la derniere version globale...
pymanager exec -c "import sys; print('Version globale :', sys.version.split()[0])"
if errorlevel 1 (
    echo ERREUR : Python est introuvable.
    pause
    exit /b 1
)

echo.
echo [2/6] Mise a jour de pip (global)...
pymanager exec -m ensurepip --upgrade > nul 2>&1
pymanager exec -m pip install --upgrade --no-warn-script-location pip

echo.
echo [3/6] Installation des modules principaux (global - wheels uniquement)...
pymanager exec -m pip install --upgrade --no-warn-script-location --only-binary=:all: numpy pandas matplotlib sympy openpyxl pywin32 playwright pypdf python-docx jupyterlab notebook
if errorlevel 1 (
    echo ATTENTION : Certains modules n'ont pas encore de wheel pour cette version tres recente.
    echo Ils seront utilisables dans stable.venv.
) else (
    pymanager exec -m playwright install chromium
)

echo.
echo [4/6] Configuration permanente de Jupyter...
pymanager exec -c "from pathlib import Path; from jupyter_core.paths import jupyter_config_dir; p=Path(jupyter_config_dir())/'jupyter_server_config.py'; p.parent.mkdir(parents=True, exist_ok=True); s=p.read_text(encoding='utf-8') if p.exists() else ''; ligne='c.ServerApp.use_redirect_file = False'; s=s.replace(ligne, ''); p.write_text(s.rstrip()+'\n\n'+ligne+'\n', encoding='utf-8')" 2>nul

echo.
echo [5/6] Gestion de l'environnement stable (%VENV_DIR%)...
if not exist "%VENV_DIR%" (
    echo L'environnement stable.venv n'existe pas encore.
    pymanager list
    set /p STABLE_VER="Entrez le numero de version stable a utiliser (ex: 3.13) : "
    pymanager exec -V:%STABLE_VER% -m venv "%VENV_DIR%"
    if errorlevel 1 (
        echo ERREUR : Impossible de creer stable.venv avec la version %STABLE_VER%.
        pause
        exit /b 1
    )
) else (
    echo L'environnement %VENV_DIR% existe deja. Mise a jour des modules...
)

"%VENV_DIR%\Scripts\python.exe" -m pip install --upgrade --no-warn-script-location pip
"%VENV_DIR%\Scripts\python.exe" -m pip install --upgrade --no-warn-script-location manim py5 pygame pyxel numpy pandas matplotlib sympy openpyxl pywin32 playwright pypdf python-docx
"%VENV_DIR%\Scripts\python.exe" -m playwright install chromium

echo.
echo ==========================================
echo   [6/6] BILAN DES MODULES INSTALLES
echo ==========================================
echo.
echo --- Environnement Global ---
pymanager exec -m pip list --format=columns
echo.
echo --- Environnement Stable (stable.venv) ---
"%VENV_DIR%\Scripts\python.exe" -m pip list --format=columns

echo.
echo ==========================================
echo       INSTALLATION TERMINEE
echo ==========================================
pause
endlocal