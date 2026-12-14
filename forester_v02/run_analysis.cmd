@echo off
setlocal
cd /d "%~dp0"
java -jar "analysis\target\forester-mechanics-0.2.0.jar" "design_spec.json" "results"
if errorlevel 1 exit /b 1
echo Calculation completed. Rebuild CAD, viewer and report after changing the specification.
endlocal
