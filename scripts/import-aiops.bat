@echo off
chcp 65001 >nul
echo === TraceGuard: 一键导入 AIOps 数据 ===
echo 请确保：
echo   1) Python AI 服务已启动 (端口 8000)
echo   2) Spring Boot 已启动 (端口 8080)
echo.

set /p TOKEN=请输入登录后的 Bearer Token (或直接回车用默认登录获取): 

if "%TOKEN%"=="" (
  echo 正在登录 admin...
  for /f "delims=" %%i in ('curl -s -X POST http://localhost:8080/api/auth/login -H "Content-Type: application/json" -d "{\"username\":\"admin\",\"password\":\"admin123\"}"') do set LOGIN=%%i
  echo %LOGIN%
  echo.
  echo 请从上面 JSON 中复制 token，或在前端仪表盘点击「导入 AIOps 数据」按钮。
  pause
  exit /b 0
)

curl -s -X POST "http://localhost:8080/api/trace/import-aiops?limit=30&detect=true&source=test" -H "Authorization: Bearer %TOKEN%"
echo.
echo 完成。请打开 http://localhost:5173/history 查看结果。
pause
