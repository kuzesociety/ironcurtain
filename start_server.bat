
@echo off
cd ..
python -m uvicorn iron_curtain.src.api.main:app --reload
pause
