@echo off
chcp 65001 >nul
echo ========================================
echo   Cursor 右键菜单添加工具
echo ========================================
echo.

REM 检测 Cursor 安装路径
set CURSOR_PATH=

REM 方法1: 检查默认安装路径
if exist "%LocalAppData%\Programs\cursor\Cursor.exe" (
    set "CURSOR_PATH=%LocalAppData%\Programs\cursor\Cursor.exe"
    echo [检测到] 默认路径: %CURSOR_PATH%
)

REM 方法2: 检查 Program Files
if "%CURSOR_PATH%"=="" (
    if exist "C:\Program Files\cursor\Cursor.exe" (
        set "CURSOR_PATH=C:\Program Files\cursor\Cursor.exe"
        echo [检测到] Program Files: %CURSOR_PATH%
    )
)

REM 方法3: 检查 D 盘 Program Files
if "%CURSOR_PATH%"=="" (
    if exist "D:\Program Files\cursor\Cursor.exe" (
        set "CURSOR_PATH=D:\Program Files\cursor\Cursor.exe"
        echo [检测到] D盘 Program Files: %CURSOR_PATH%
    )
)

REM 方法4: 检查其他常见路径
if "%CURSOR_PATH%"=="" (
    if exist "C:\Program Files (x86)\cursor\Cursor.exe" (
        set "CURSOR_PATH=C:\Program Files (x86)\cursor\Cursor.exe"
        echo [检测到] Program Files (x86): %CURSOR_PATH%
    )
)

REM 如果还没找到，尝试通过注册表查找
if "%CURSOR_PATH%"=="" (
    for /f "tokens=2*" %%a in ('reg query "HKCU\Software\Microsoft\Windows\CurrentVersion\Uninstall\cursor" /v InstallLocation 2^>nul') do (
        if exist "%%b\Cursor.exe" (
            set "CURSOR_PATH=%%b\Cursor.exe"
            echo [检测到] 注册表路径: %CURSOR_PATH%
        )
    )
)

REM 如果仍然没找到，提示用户手动输入
if "%CURSOR_PATH%"=="" (
    echo [未找到] 无法自动检测 Cursor 安装路径
    echo.
    set /p CURSOR_PATH="请输入 Cursor.exe 的完整路径: "
    if not exist "%CURSOR_PATH%" (
        echo [错误] 路径不存在: %CURSOR_PATH%
        pause
        exit /b 1
    )
)

echo.
echo [确认] 使用路径: %CURSOR_PATH%
echo.

REM 将路径中的反斜杠转换为双反斜杠（用于注册表）
set "CURSOR_PATH_REG=%CURSOR_PATH:\=\\%"

REM 生成临时注册表文件
set "TEMP_REG=%TEMP%\cursor_context_menu.reg"
(
    echo Windows Registry Editor Version 5.00
    echo.
    echo ; 1. 右键点击文件夹背景空白处
    echo [HKEY_CLASSES_ROOT\Directory\Background\shell\Cursor]
    echo @="Open with Cursor"
    echo "Icon"="%CURSOR_PATH_REG%"
    echo.
    echo [HKEY_CLASSES_ROOT\Directory\Background\shell\Cursor\command]
    echo @="\"%CURSOR_PATH_REG%\" \"%%V\""
    echo.
    echo ; 2. 右键点击文件夹图标
    echo [HKEY_CLASSES_ROOT\Directory\shell\Cursor]
    echo @="Open with Cursor"
    echo "Icon"="%CURSOR_PATH_REG%"
    echo.
    echo [HKEY_CLASSES_ROOT\Directory\shell\Cursor\command]
    echo @="\"%CURSOR_PATH_REG%\" \"%%1\""
) > "%TEMP_REG%"

echo [生成] 临时注册表文件已创建
echo.

REM 导入注册表
echo [执行] 正在导入注册表...
regedit /s "%TEMP_REG%"

if %errorlevel% equ 0 (
    echo [成功] Cursor 右键菜单已添加！
    echo.
    echo 现在可以右键点击文件夹或文件夹背景，选择 "Open with Cursor"
) else (
    echo [失败] 注册表导入失败，请以管理员身份运行此脚本
)

REM 清理临时文件
del "%TEMP_REG%" >nul 2>&1

echo.
pause

