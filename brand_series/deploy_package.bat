@echo off
echo ================================================
echo Brand Series 模块打包工具
echo ================================================
echo.
echo 正在创建生产环境部署包...

:: 创建打包目录
set package_dir=brand_series_v18.0.1.1.0
if exist %package_dir% rmdir /s /q %package_dir%
mkdir %package_dir%

:: 复制必要文件
echo 复制模块文件...
xcopy /s /e /q /exclude:exclude.txt .\ %package_dir%\

:: 创建版本文件
echo 18.0.1.1.0 > %package_dir%\VERSION.txt
echo 创建时间: %date% %time% >> %package_dir%\VERSION.txt
echo 模块: Brand Series >> %package_dir%\VERSION.txt
echo 兼容: Odoo 18.0+ >> %package_dir%\VERSION.txt

:: 创建压缩包
echo 创建压缩包...
if exist %package_dir%.zip del %package_dir%.zip
powershell Compress-Archive -Path %package_dir% -DestinationPath %package_dir%.zip

echo.
echo ================================================
echo 打包完成！
echo 文件名: %package_dir%.zip
echo 请将此文件部署到生产环境
echo ================================================
pause