@echo off
setlocal
pushd "%~dp0"
java -jar analysis\target\forester-terrain-0.3.0.jar base_machine_spec.json terrain_spec.json rerun_all all
set "FORESTER_EXIT_CODE=%ERRORLEVEL%"
popd
exit /b %FORESTER_EXIT_CODE%
