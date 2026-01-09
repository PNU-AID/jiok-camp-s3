#!/usr/bin/env python3
"""
Maze Game Replay Visualizer
- 정적 플롯: 맵 + 전체 경로, 골까지 거리 그래프
- 애니메이션: 턴별 진행 과정 (GIF/MP4 저장 가능)

사용법:
  python visualize_replay.py <replay.jsonl>
  python visualize_replay.py data/replays/job_99999/replay.jsonl
  python visualize_replay.py data/replays/job_99999/replay.jsonl --animate
  python visualize_replay.py data/replays/job_99999/replay.jsonl --save-gif out.gif
  python visualize_replay.py data/replays/job_99999/replay.jsonl --save-mp4 out.mp4
"""
import json
import sys
from pathlib import Path
import argparse
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation


# ========== 1) 파싱 ==========

def load_events(log_path: str):
    """JSONL 파일에서 이벤트 로드"""
    lines = Path(log_path).read_text(encoding="utf-8").splitlines()
    events = []
    for ln in lines:
        ln = ln.strip()
        if not ln:
            continue
        events.append(json.loads(ln))
    return events


def parse_game(events):
    """이벤트 리스트를 게임 데이터로 변환"""
    start = next(e for e in events if e.get("type") == "START")
    turns = [e for e in events if e.get("type") == "TURN"]
    end = next(e for e in events if e.get("type") == "END")
    
    w, h = start["w"], start["h"]
    grid_lines = start["map"]
    
    # wall=1, free=0
    walls = np.zeros((h, w), dtype=int)
    for y, row in enumerate(grid_lines):
        for x, ch in enumerate(row):
            walls[y, x] = 1 if ch == "#" else 0
    
    start_a = tuple(start["start_a"])
    start_b = tuple(start["start_b"])
    goal = tuple(start["goal"])
    
    # 위치 추적
    pos_a = [start_a]
    pos_b = [start_b]
    act_a, act_b = [], []
    res_a, res_b = [], []
    timeout_a, timeout_b = [], []
    
    for t in turns:
        pos_a.append(tuple(t["a"]["pos"]))
        pos_b.append(tuple(t["b"]["pos"]))
        act_a.append(t["a"]["action"])
        act_b.append(t["b"]["action"])
        res_a.append(t["a"]["result_s"])
        res_b.append(t["b"]["result_s"])
        timeout_a.append(t["a"].get("timeout", False))
        timeout_b.append(t["b"].get("timeout", False))
    
    pos_a = np.array(pos_a)
    pos_b = np.array(pos_b)
    
    return {
        "start": start,
        "turns": turns,
        "end": end,
        "w": w,
        "h": h,
        "walls": walls,
        "start_a": start_a,
        "start_b": start_b,
        "goal": goal,
        "pos_a": pos_a,
        "pos_b": pos_b,
        "act_a": np.array(act_a),
        "act_b": np.array(act_b),
        "res_a": np.array(res_a),
        "res_b": np.array(res_b),
        "timeout_a": timeout_a,
        "timeout_b": timeout_b,
    }


def manhattan_series(pos, goal):
    """맨해튼 거리 계산"""
    return np.abs(pos[:, 0] - goal[0]) + np.abs(pos[:, 1] - goal[1])


# ========== 2) 정적 플롯 ==========

def plot_static(game):
    """맵 + 경로, 거리 그래프"""
    walls = game["walls"]
    w, h = game["w"], game["h"]
    goal = game["goal"]
    start_a = game["start_a"]
    start_b = game["start_b"]
    pos_a = game["pos_a"]
    pos_b = game["pos_b"]
    end = game["end"]
    start = game["start"]
    
    fig, axes = plt.subplots(1, 2, figsize=(15, 7))
    
    # (A) 맵 + 경로
    ax1 = axes[0]
    ax1.imshow(walls, cmap="gray", interpolation="nearest")
    ax1.scatter([goal[0]], [goal[1]], marker="*", s=300, c="gold", edgecolors="black", linewidths=2, label="Goal", zorder=10)
    ax1.scatter([start_a[0]], [start_a[1]], marker="o", s=100, c="blue", edgecolors="black", linewidths=1.5, label="Start A", zorder=9)
    ax1.scatter([start_b[0]], [start_b[1]], marker="s", s=100, c="red", edgecolors="black", linewidths=1.5, label="Start B", zorder=9)
    ax1.plot(pos_a[:, 0], pos_a[:, 1], linewidth=2.5, color="blue", alpha=0.7, label="Path A")
    ax1.plot(pos_b[:, 0], pos_b[:, 1], linewidth=2.5, color="red", alpha=0.7, label="Path B")
    ax1.scatter([pos_a[-1, 0]], [pos_a[-1, 1]], marker="o", s=150, c="darkblue", edgecolors="yellow", linewidths=2, label="End A", zorder=8)
    ax1.scatter([pos_b[-1, 0]], [pos_b[-1, 1]], marker="s", s=150, c="darkred", edgecolors="yellow", linewidths=2, label="End B", zorder=8)
    ax1.set_title(f'Game {start.get("game_no")} | Winner: {end["winner"]} ({end["reason"]})', fontsize=14, fontweight="bold")
    ax1.set_xlim(-0.5, w - 0.5)
    ax1.set_ylim(h - 0.5, -0.5)
    ax1.set_xticks(range(w))
    ax1.set_yticks(range(h))
    ax1.grid(True, linewidth=0.5, alpha=0.3)
    ax1.legend(loc="upper right", fontsize=10)
    ax1.set_xlabel("X", fontsize=11)
    ax1.set_ylabel("Y", fontsize=11)
    
    # (B) 거리 그래프
    ax2 = axes[1]
    dist_a = manhattan_series(pos_a, goal)
    dist_b = manhattan_series(pos_b, goal)
    ax2.plot(dist_a, marker="o", markersize=4, linewidth=2, label="A Manhattan distance", color="blue")
    ax2.plot(dist_b, marker="s", markersize=4, linewidth=2, label="B Manhattan distance", color="red")
    ax2.axhline(0, color="gold", linestyle="--", linewidth=2, label="Goal (dist=0)")
    ax2.set_title("Distance to Goal (Lower is Better)", fontsize=14, fontweight="bold")
    ax2.set_xlabel("Step (0 = initial position)", fontsize=11)
    ax2.set_ylabel("Manhattan Distance", fontsize=11)
    ax2.grid(True, linewidth=0.5, alpha=0.3)
    ax2.legend(fontsize=10)
    
    plt.tight_layout()
    plt.show()
    
    # 요약 출력
    print("\n" + "=" * 60)
    print("GAME SUMMARY")
    print("=" * 60)
    print(f"Game ID:       {start.get('game_no')}")
    print(f"Seed:          {start.get('seed')}")
    print(f"Map Size:      {w}x{h}")
    print(f"Vision Radius: {start.get('vision_r')}")
    print(f"Turn Limit:    {start.get('turn_limit')}")
    print(f"Budget A/B:    {start.get('budget_a')} / {start.get('budget_b')}")
    print("-" * 60)
    print(f"Winner:        {end['winner']}")
    print(f"Reason:        {end['reason']}")
    print(f"Turns:         {end.get('turns', len(game['turns']))}")
    print("-" * 60)
    print(f"Player A:")
    print(f"  Start:       {tuple(pos_a[0])}")
    print(f"  End:         {tuple(pos_a[-1])}")
    print(f"  Final Dist:  {int(dist_a[-1])}")
    print(f"  Timeouts:    {sum(game['timeout_a'])}")
    print(f"Player B:")
    print(f"  Start:       {tuple(pos_b[0])}")
    print(f"  End:         {tuple(pos_b[-1])}")
    print(f"  Final Dist:  {int(dist_b[-1])}")
    print(f"  Timeouts:    {sum(game['timeout_b'])}")
    print("=" * 60 + "\n")


# ========== 3) 애니메이션 ==========

def animate_game(game, save_path=None, fps=5):
    """
    턴별 애니메이션
    save_path:
      - None: 화면에만 표시
      - "out.gif": GIF 저장 (pillow 필요)
      - "out.mp4": MP4 저장 (ffmpeg 필요)
    """
    walls = game["walls"]
    w, h = game["w"], game["h"]
    goal = game["goal"]
    start = game["start"]
    end = game["end"]
    pos_a = game["pos_a"]
    pos_b = game["pos_b"]
    act_a = game["act_a"]
    act_b = game["act_b"]
    res_a = game["res_a"]
    res_b = game["res_b"]
    
    n_frames = len(pos_a)  # 초기 위치 포함
    
    fig, ax = plt.subplots(figsize=(9, 9))
    ax.imshow(walls, cmap="gray", interpolation="nearest")
    ax.set_xlim(-0.5, w - 0.5)
    ax.set_ylim(h - 0.5, -0.5)
    ax.set_xticks(range(w))
    ax.set_yticks(range(h))
    ax.grid(True, linewidth=0.5, alpha=0.3)
    
    # 골 (고정)
    ax.scatter([goal[0]], [goal[1]], marker="*", s=300, c="gold", edgecolors="black", linewidths=2, zorder=10)
    
    # 경로 라인 (동적)
    (line_a,) = ax.plot([], [], linewidth=2.5, color="blue", alpha=0.7, label="Path A")
    (line_b,) = ax.plot([], [], linewidth=2.5, color="red", alpha=0.7, label="Path B")
    
    # 현재 위치 (동적)
    scat_a = ax.scatter([], [], marker="o", s=150, c="blue", edgecolors="yellow", linewidths=2, label="A", zorder=8)
    scat_b = ax.scatter([], [], marker="s", s=150, c="red", edgecolors="yellow", linewidths=2, label="B", zorder=8)
    
    # 타이틀 (동적)
    title = ax.text(
        0.5, 1.02, "",
        transform=ax.transAxes,
        ha="center", va="bottom",
        fontsize=12, fontweight="bold"
    )
    
    ax.legend(loc="upper right", fontsize=10)
    ax.set_xlabel("X", fontsize=11)
    ax.set_ylabel("Y", fontsize=11)
    
    action_names = {0: "STAY", 1: "UP", 2: "RIGHT", 3: "DOWN", 4: "LEFT"}
    result_names = {0: "TIMEOUT", 1: "OK", 2: "WALL", 3: "COLLISION", 4: "PRIORITY_WIN"}
    
    def update(frame):
        # 경로
        line_a.set_data(pos_a[: frame + 1, 0], pos_a[: frame + 1, 1])
        line_b.set_data(pos_b[: frame + 1, 0], pos_b[: frame + 1, 1])
        
        # 현재 위치
        scat_a.set_offsets([pos_a[frame, 0], pos_a[frame, 1]])
        scat_b.set_offsets([pos_b[frame, 0], pos_b[frame, 1]])
        
        # 타이틀
        if frame == 0:
            info = "Turn 0 (Initial Position)"
        else:
            t = frame - 1
            act_a_name = action_names.get(int(act_a[t]), "?")
            act_b_name = action_names.get(int(act_b[t]), "?")
            res_a_name = result_names.get(int(res_a[t]), "?")
            res_b_name = result_names.get(int(res_b[t]), "?")
            info = (
                f"Turn {frame} | "
                f"A: {act_a_name}→{res_a_name} {tuple(pos_a[frame])} | "
                f"B: {act_b_name}→{res_b_name} {tuple(pos_b[frame])}"
            )
        
        title.set_text(f'Game {start.get("game_no")} | {end["winner"]} ({end["reason"]})\n{info}')
        
        return line_a, line_b, scat_a, scat_b, title
    
    anim = FuncAnimation(fig, update, frames=n_frames, interval=1000 / fps, blit=False)
    
    if save_path:
        save_path = str(save_path)
        if save_path.lower().endswith(".gif"):
            print(f"Saving GIF: {save_path} (this may take a while...)")
            anim.save(save_path, writer="pillow", fps=fps)
            print(f"✅ Saved: {save_path}")
        elif save_path.lower().endswith(".mp4"):
            print(f"Saving MP4: {save_path} (this may take a while...)")
            anim.save(save_path, writer="ffmpeg", fps=fps)
            print(f"✅ Saved: {save_path}")
        else:
            raise ValueError("save_path must end with .gif or .mp4")
    else:
        plt.show()


# ========== 4) 메인 ==========

def main():
    parser = argparse.ArgumentParser(
        description="Visualize game replay from JSONL log",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python visualize_replay.py data/replays/job_99999/replay.jsonl
  python visualize_replay.py data/replays/job_99999/replay.jsonl --animate
  python visualize_replay.py data/replays/job_99999/replay.jsonl --save-gif out.gif
  python visualize_replay.py data/replays/job_99999/replay.jsonl --save-mp4 out.mp4 --fps 10
        """
    )
    parser.add_argument("replay_file", help="Path to replay.jsonl file")
    parser.add_argument("--animate", action="store_true", help="Show animation (interactive)")
    parser.add_argument("--save-gif", metavar="PATH", help="Save animation as GIF")
    parser.add_argument("--save-mp4", metavar="PATH", help="Save animation as MP4 (requires ffmpeg)")
    parser.add_argument("--fps", type=int, default=5, help="Frames per second for animation (default: 5)")
    
    args = parser.parse_args()
    
    if not Path(args.replay_file).exists():
        print(f"❌ Error: File not found: {args.replay_file}")
        sys.exit(1)
    
    print(f"Loading replay: {args.replay_file}")
    events = load_events(args.replay_file)
    print(f"✅ Loaded {len(events)} events")
    
    game = parse_game(events)
    
    # 정적 플롯 (항상 표시)
    plot_static(game)
    
    # 애니메이션 (옵션)
    if args.save_gif:
        animate_game(game, save_path=args.save_gif, fps=args.fps)
    elif args.save_mp4:
        animate_game(game, save_path=args.save_mp4, fps=args.fps)
    elif args.animate:
        animate_game(game, fps=args.fps)


if __name__ == "__main__":
    main()

