@echo off
chcp 65001 >nul
cd /d "%~dp0"
java -jar analysis\target\forester-mechanics-0.1.0.jar design_spec.json results
if errorlevel 1 exit /b 1
echo Расчёт завершён. Результаты находятся в папке results.
