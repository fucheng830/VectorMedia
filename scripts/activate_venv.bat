@echo off
REM VectorMedia 虚拟环境激活脚本

echo [INFO] 激活 VectorMedia Python 虚拟环境...

REM 切换到项目根目录
cd /d "G:\程序\workspace\project\fucheng\Service\VectorMedia"

REM 激活虚拟环境
call .venv\Scripts\activate

echo [SUCCESS] 虚拟环境已激活！
echo [INFO] Python版本: 
python --version

echo [INFO] 已安装的主要包:
pip list | findstr "fastapi\|uvicorn\|sqlalchemy\|redis\|minio"

echo.
echo [INFO] 可用命令:
echo   - 启动后端: cd backend ^&^& uvicorn app.main:app --reload
echo   - 运行测试: pytest
echo   - 代码格式化: black . ^&^& isort .
echo   - 代码检查: flake8 . ^&^& mypy .
echo.

cmd /k