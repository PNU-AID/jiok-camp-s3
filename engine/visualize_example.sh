#!/bin/bash
# Replay 시각화 예제 스크립트

echo "================================"
echo "Replay Visualization Example"
echo "================================"
echo ""

# 1. 게임 실행
echo "[Step 1] Running test game..."
python test_local_game.py

# 2. Replay 파일 찾기
REPLAY_FILE=$(find data/replays -name "replay.jsonl" | head -1)

if [ -z "$REPLAY_FILE" ]; then
    echo "❌ No replay file found!"
    exit 1
fi

echo ""
echo "✅ Found replay: $REPLAY_FILE"
echo ""

# 3. 시각화
echo "[Step 2] Visualizing replay..."
echo "  - Static plots will open in a new window"
echo "  - Close the window to continue"
echo ""

python visualize_replay.py "$REPLAY_FILE"

echo ""
echo "================================"
echo "✅ Done!"
echo ""
echo "To create animations:"
echo "  python visualize_replay.py $REPLAY_FILE --animate"
echo "  python visualize_replay.py $REPLAY_FILE --save-gif output.gif"
echo "================================"

