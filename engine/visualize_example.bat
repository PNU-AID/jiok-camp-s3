@echo off
REM Replay 시각화 예제 스크립트 (Windows)

echo ================================
echo Replay Visualization Example
echo ================================
echo.

REM 1. 게임 실행
echo [Step 1] Running test game...
python test_local_game.py

REM 2. Replay 파일 찾기
set REPLAY_FILE=
for /r data\replays %%f in (replay.jsonl) do (
    set REPLAY_FILE=%%f
    goto :found
)

:found
if "%REPLAY_FILE%"=="" (
    echo ❌ No replay file found!
    exit /b 1
)

echo.
echo ✅ Found replay: %REPLAY_FILE%
echo.

REM 3. 시각화
echo [Step 2] Visualizing replay...
echo   - Static plots will open in a new window
echo   - Close the window to continue
echo.

python visualize_replay.py "%REPLAY_FILE%"

echo.
echo ================================
echo ✅ Done!
echo.
echo To create animations:
echo   python visualize_replay.py "%REPLAY_FILE%" --animate
echo   python visualize_replay.py "%REPLAY_FILE%" --save-gif output.gif
echo ================================

