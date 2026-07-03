@echo off
REM ???????? PYTHONPATH?? backend.app ???
set PYTHONPATH=D:\cv\AiAlgorithm\NLP\ITSMultiAgent;%PYTHONPATH%
cd /d D:\cv\AiAlgorithm\NLP\ITSMultiAgent\backend\app\infrastructure\tools\mcp
D:\Anaconda\envs\order_food\python.exe mcp_service.py
pause
