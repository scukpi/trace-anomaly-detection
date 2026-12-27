@echo off
REM TraceGuard 一键训练脚本 (Windows)
echo === TraceGuard 模型训练 ===
cd /d "%~dp0ml"
pip install -r requirements.txt
python trace_generator.py
python train.py --model gat
python evaluate_cli.py --model both
echo.
echo === 完成 ===
echo 模型已保存至: ..\data\processed\gat_model.pt
echo 启动 AI 服务: python -m uvicorn api.main:app --port 8000
pause
