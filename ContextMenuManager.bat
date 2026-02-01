@echo off
chcp 65001 >nul
setlocal enabledelayedexpansion

:MAIN_MENU
cls
echo ========================================
echo    开发工具右键菜单管理器
echo ========================================
echo.
echo [1] 添加右键菜单
echo [2] 移除右键菜单
echo [3] 查看已添加的软件
echo [4] 退出
echo.
set /p choice="请选择操作 (1-4): "

if "%choice%"=="1" goto ADD_MENU
if "%choice%"=="2" goto REMOVE_MENU
if "%choice%"=="3" goto VIEW_MENU
if "%choice%"=="4" goto END
goto MAIN_MENU

:ADD_MENU
cls
echo ========================================
echo    添加右键菜单
echo ========================================
echo.
echo [1] Cursor
echo [2] PyCharm
echo [3] VS Code
echo [4] IntelliJ IDEA
echo [5] WebStorm
echo [6] Android Studio
echo [7] 自定义软件
echo [8] 返回主菜单
echo.
set /p app_choice="请选择要添加的软件 (1-8): "

if "%app_choice%"=="1" call :ADD_APP "Cursor" "cursor" "Cursor.exe"
if "%app_choice%"=="2" call :ADD_APP "PyCharm" "PyCharm" "pycharm64.exe"
if "%app_choice%"=="3" call :ADD_APP "VS Code" "Code" "Code.exe"
if "%app_choice%"=="4" call :ADD_APP "IntelliJ IDEA" "idea" "idea64.exe"
if "%app_choice%"=="5" call :ADD_APP "WebStorm" "WebStorm" "webstorm64.exe"
if "%app_choice%"=="6" call :ADD_APP "Android Studio" "Android Studio" "studio64.exe"
if "%app_choice%"=="7" call :ADD_CUSTOM
if "%app_choice%"=="8" goto MAIN_MENU
goto ADD_MENU

:ADD_APP
set "app_name=%~1"
set "app_folder=%~2"
set "app_exe=%~3"

echo.
echo [检测中] 正在查找 %app_name%...
set "APP_PATH="

REM 检测路径列表
set "paths[0]=%LocalAppData%\Programs\%app_folder%\%app_exe%"
set "paths[1]=C:\Program Files\%app_folder%\%app_exe%"
set "paths[2]=D:\Program Files\%app_folder%\%app_exe%"
set "paths[3]=C:\Program Files (x86)\%app_folder%\%app_exe%"
set "paths[4]=D:\Program Files (x86)\%app_folder%\%app_exe%"

REM 特殊路径处理
if "%app_folder%"=="PyCharm" (
    set "paths[5]=%LocalAppData%\Programs\JetBrains\PyCharm*\bin\pycharm64.exe"
    set "paths[6]=C:\Program Files\JetBrains\PyCharm*\bin\pycharm64.exe"
)
if "%app_folder%"=="idea" (
    set "paths[5]=%LocalAppData%\Programs\JetBrains\IntelliJ IDEA*\bin\idea64.exe"
    set "paths[6]=C:\Program Files\JetBrains\IntelliJ IDEA*\bin\idea64.exe"
)
if "%app_folder%"=="WebStorm" (
    set "paths[5]=%LocalAppData%\Programs\JetBrains\WebStorm*\bin\webstorm64.exe"
    set "paths[6]=C:\Program Files\JetBrains\WebStorm*\bin\webstorm64.exe"
)
if "%app_folder%"=="Android Studio" (
    set "paths[5]=%LocalAppData%\Programs\Android\Android Studio\bin\studio64.exe"
    set "paths[6]=C:\Program Files\Android\Android Studio\bin\studio64.exe"
)

REM 遍历检测路径
for /l %%i in (0,1,10) do (
    if defined paths[%%i] (
        set "test_path=!paths[%%i]!"
        REM 处理通配符路径
        if "!test_path:*=!" neq "!test_path!" (
            for /d %%p in ("!test_path!") do (
                if exist "%%p" (
                    set "APP_PATH=%%p"
                    echo [检测到] %%p
                    goto :FOUND_PATH
                )
            )
        ) else (
            if exist "!test_path!" (
                set "APP_PATH=!test_path!"
                echo [检测到] !test_path!
                goto :FOUND_PATH
            )
        )
    )
)

REM 通过注册表查找
for /f "tokens=2*" %%a in ('reg query "HKCU\Software\Microsoft\Windows\CurrentVersion\Uninstall\*" /s /v InstallLocation 2^>nul ^| findstr /i "%app_folder%"') do (
    if exist "%%b\%app_exe%" (
        set "APP_PATH=%%b\%app_exe%"
        echo [检测到] 注册表路径: %%b\%app_exe%
        goto :FOUND_PATH
    )
)

REM 如果没找到，提示手动输入
if "%APP_PATH%"=="" (
    echo [未找到] 无法自动检测 %app_name% 安装路径
    echo.
    set /p APP_PATH="请输入 %app_exe% 的完整路径: "
    if not exist "%APP_PATH%" (
        echo [错误] 路径不存在: %APP_PATH%
        pause
        goto :eof
    )
)

:FOUND_PATH
echo [确认] 使用路径: %APP_PATH%
echo.

REM 将路径中的反斜杠转换为双反斜杠
set "APP_PATH_REG=%APP_PATH:\=\\%"

REM 生成临时注册表文件
set "TEMP_REG=%TEMP%\%app_name%_context_menu.reg"
(
    echo Windows Registry Editor Version 5.00
    echo.
    echo ; 右键点击文件夹背景空白处
    echo [HKEY_CLASSES_ROOT\Directory\Background\shell\%app_name%]
    echo @="Open with %app_name%"
    echo "Icon"="%APP_PATH_REG%"
    echo.
    echo [HKEY_CLASSES_ROOT\Directory\Background\shell\%app_name%\command]
    echo @="\"%APP_PATH_REG%\" \"%%V\""
    echo.
    echo ; 右键点击文件夹图标
    echo [HKEY_CLASSES_ROOT\Directory\shell\%app_name%]
    echo @="Open with %app_name%"
    echo "Icon"="%APP_PATH_REG%"
    echo.
    echo [HKEY_CLASSES_ROOT\Directory\shell\%app_name%\command]
    echo @="\"%APP_PATH_REG%\" \"%%1\""
) > "%TEMP_REG%"

echo [执行] 正在导入注册表...
regedit /s "%TEMP_REG%"

if %errorlevel% equ 0 (
    echo [成功] %app_name% 右键菜单已添加！
) else (
    echo [失败] 注册表导入失败，请以管理员身份运行此脚本
)

del "%TEMP_REG%" >nul 2>&1
echo.
pause
goto :eof

:ADD_CUSTOM
echo.
set /p CUSTOM_NAME="请输入软件名称: "
set /p CUSTOM_EXE="请输入可执行文件名 (如: app.exe): "
set /p CUSTOM_PATH="请输入完整路径: "

if not exist "%CUSTOM_PATH%" (
    echo [错误] 路径不存在: %CUSTOM_PATH%
    pause
    goto :eof
)

call :ADD_APP "%CUSTOM_NAME%" "Custom" "%CUSTOM_EXE%"
set "APP_PATH=%CUSTOM_PATH%"
goto :FOUND_PATH

:REMOVE_MENU
cls
echo ========================================
echo    移除右键菜单
echo ========================================
echo.
echo [1] Cursor
echo [2] PyCharm
echo [3] VS Code
echo [4] IntelliJ IDEA
echo [5] WebStorm
echo [6] Android Studio
echo [7] 自定义软件名称
echo [8] 返回主菜单
echo.
set /p remove_choice="请选择要移除的软件 (1-8): "

if "%remove_choice%"=="1" call :REMOVE_APP "Cursor"
if "%remove_choice%"=="2" call :REMOVE_APP "PyCharm"
if "%remove_choice%"=="3" call :REMOVE_APP "Code"
if "%remove_choice%"=="4" call :REMOVE_APP "IntelliJ IDEA"
if "%remove_choice%"=="5" call :REMOVE_APP "WebStorm"
if "%remove_choice%"=="6" call :REMOVE_APP "Android Studio"
if "%remove_choice%"=="7" call :REMOVE_CUSTOM
if "%remove_choice%"=="8" goto MAIN_MENU
goto REMOVE_MENU

:REMOVE_APP
set "app_name=%~1"

set "TEMP_REG=%TEMP%\%app_name%_remove.reg"
(
    echo Windows Registry Editor Version 5.00
    echo.
    echo [-HKEY_CLASSES_ROOT\Directory\Background\shell\%app_name%]
    echo [-HKEY_CLASSES_ROOT\Directory\shell\%app_name%]
) > "%TEMP_REG%"

echo [执行] 正在移除 %app_name% 的右键菜单...
regedit /s "%TEMP_REG%"

if %errorlevel% equ 0 (
    echo [成功] %app_name% 右键菜单已移除！
) else (
    echo [失败] 注册表操作失败，请以管理员身份运行此脚本
)

del "%TEMP_REG%" >nul 2>&1
echo.
pause
goto :eof

:REMOVE_CUSTOM
echo.
set /p CUSTOM_REMOVE="请输入要移除的软件名称: "
call :REMOVE_APP "%CUSTOM_REMOVE%"
goto :eof

:VIEW_MENU
cls
echo ========================================
echo    已添加的右键菜单
echo ========================================
echo.
echo [检查中] 正在扫描注册表...
echo.

set "found=0"
for /f "tokens=*" %%a in ('reg query "HKEY_CLASSES_ROOT\Directory\shell" 2^>nul') do (
    set "key=%%a"
    set "key=!key:HKEY_CLASSES_ROOT\Directory\shell\=!"
    if "!key!" neq "" (
        echo   - !key!
        set "found=1"
    )
)

if "!found!"=="0" (
    echo [提示] 未找到已添加的右键菜单
) else (
    echo.
    echo [提示] 以上是已添加到文件夹右键菜单的软件
)

echo.
pause
goto MAIN_MENU

:END
echo.
echo 感谢使用！
timeout /t 1 >nul
exit

