@echo off
chcp 65001 >nul
echo.
echo ========================================
echo     车流量统计系统 - 一键启动
echo ========================================
echo.

:: 检查视频文件
if not exist "res\video1.mp4" (
    echo [错误] 未找到视频文件！
    echo 请将视频命名为：res\video1.mp4
    echo.
    pause
    exit /b
)

:: 启动 FFmpeg 推流（后台运行）
echo [1/2] 正在推流：res\video1.mp4 → udp://127.0.0.1:8554
start "" ffmpeg -re -stream_loop -1 -i res\video1.mp4 ^
  -fflags nobuffer -flags low_delay -probesize 32 ^
  -f mpegts udp://127.0.0.1:8554

:: 等待推流稳定
timeout /t 3 >nul

echo.
echo 统计结束。
echo.
pause