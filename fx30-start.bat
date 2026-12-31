@echo off
setlocal
if not defined FX30_WSL_DISTRO set "FX30_WSL_DISTRO=Ubuntu"
if not defined FX30_WSL_ROOT set "FX30_WSL_ROOT=/root/fx30/fx30-qemu"
wsl.exe -d "%FX30_WSL_DISTRO%" -u root --cd "%FX30_WSL_ROOT%" --exec bash tools/fx30-web.sh --open-browser %*
exit /b %errorlevel%
