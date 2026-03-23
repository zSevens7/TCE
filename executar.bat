@echo off
chcp 65001 > nul
echo ========================================================
echo        BOT DE EXTRACAO TCE-SC - CRIADO POR GABRIEL
echo ========================================================
echo.

:: 1. Verifica se o Python esta instalado
python --version >nul 2>&1
IF %ERRORLEVEL% NEQ 0 (
    echo [ERRO CRITICO] Python nao foi encontrado no seu computador!
    echo.
    echo PASSO A PASSO PARA RESOLVER:
    echo 1. Baixe o Python em: https://www.python.org/downloads/
    echo 2. Ao abrir o instalador, MARQUE A CAIXA "Add Python to PATH" la embaixo!
    echo 3. Termine a instalacao e abra este arquivo executar.bat novamente.
    echo.
    pause
    exit /b
)
echo [OK] Python detectado com sucesso!

:: 2. Instala/Atualiza as bibliotecas
echo.
echo [Aguarde] Verificando e instalando bibliotecas necessarias...
pip install -r requirements.txt > nul 2>&1
echo [OK] Bibliotecas atualizadas!
echo.

:: 3. Roda o script
echo ========================================================
echo INICIANDO O SISTEMA...
echo Lembre-se: Deixe o Excel FECHADO e preste atencao aos
echo apitos para resolver os Captchas no Chrome!
echo ========================================================
echo.
python tce_bot.py

echo.
echo Processo finalizado ou pausado.
pause