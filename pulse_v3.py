#!/usr/bin/env python3
import sys, os, time, json, math, subprocess, argparse

STATE_FILE = os.path.expanduser("~/.openclaw/memory/discord-pulse/v3_state.json")

THEMES = {
    "default": [
        (25, ['🌱', '💭', '🧠', '💡']),
        (50, ['🔨', '⚙️', '🛠️', '🏗️']),
        (75, ['⏳', '📈', '🎯', '🚧']),
        (95, ['🔥', '⚡', '💪', '✨']),
        (101,['🚀', '✅', '🎉', '🏁'])
    ],
    "bugfix": [
        (30, ['🔍', '👀', '🕵️']),
        (60, ['🩹', '🔧', '🔨']),
        (90, ['🧪', '🔬', '🩺']),
        (101,['✅', '🐛', '🗑️', '🎉'])
    ],
    "hype": [
        (30, ['👀', '🤫', '🤭']),
        (60, ['🔥', '📈', '🌶️']),
        (90, ['🚨', '🧨', '🤯']),
        (101,['🚀', '💥', '🎆', '🏆'])
    ]
}

def load_state():
    if os.path.exists(STATE_FILE):
        try:
            with open(STATE_FILE, 'r') as f:
                return json.load(f)
        except: pass
    return {"tasks": {}}

def save_state(state):
    with open(STATE_FILE, 'w') as f:
        json.dump(state, f, indent=2)

def calc_interval(progress, base, min_int, curve):
    if base < min_int: min_int = base
    p = max(0, min(100, progress)) / 100.0
    return max(min_int, int(min_int + (base - min_int) * math.pow(1 - p, curve)))

def get_emoji(progress, cursor, theme_name):
    theme = THEMES.get(theme_name, THEMES["default"])
    for limit, emojis in theme:
        if progress < limit:
            return emojis[cursor % len(emojis)]
    return theme[-1][1][-1]

def react(target, msg_id, emoji):
    cmd = [
        "openclaw", "message", "react",
        "--channel", "discord",
        "--target", target,
        "--message-id", msg_id,
        "--emoji", emoji
    ]
    subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def daemon():
    print("Daemon started. Monitoring tasks...")
    while True:
        state = load_state()
        tasks = state.get("tasks", {})
        
        if not tasks:
            time.sleep(1)
            continue
            
        now = time.time()
        changed = False
        
        for msg_id, task in list(tasks.items()):
            progress = task["progress"]
            
            # Fire if it's time OR if it reached 100% and hasn't fired the final one
            is_time = now >= task.get("next_pulse_at", 0)
            is_done = progress >= 100
            
            if is_time or is_done:
                theme = task.get("theme", "default")
                emoji = get_emoji(progress, task["tier_cursor"], theme)
                
                print(f"[{msg_id}] Pulsing {emoji} at {progress}%")
                react(task["target"], msg_id, emoji)
                
                if is_done:
                    print(f"[{msg_id}] Reached 100%. Removing task.")
                    del tasks[msg_id]
                else:
                    task["tier_cursor"] += 1
                    interval = calc_interval(progress, task["base_interval"], task["min_interval"], task["curve"])
                    task["next_pulse_at"] = now + interval
                changed = True
                
        if changed:
            state["tasks"] = tasks
            save_state(state)
            
        time.sleep(1)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="cmd")
    
    start_p = subparsers.add_parser("start")
    start_p.add_argument("--target", required=True)
    start_p.add_argument("--msg", required=True)
    start_p.add_argument("--base", type=int, default=60)
    start_p.add_argument("--theme", choices=THEMES.keys(), default="default")
    
    update_p = subparsers.add_parser("update")
    update_p.add_argument("--msg", required=True)
    update_p.add_argument("--progress", type=int)
    update_p.add_argument("--step", type=int)
    update_p.add_argument("--total", type=int)
    
    stop_p = subparsers.add_parser("stop")
    stop_p.add_argument("--msg")
    stop_p.add_argument("--all", action="store_true")
    
    subparsers.add_parser("daemon")
    
    args = parser.parse_args()
    
    if args.cmd == "start":
        state = load_state()
        state["tasks"][args.msg] = {
            "target": args.target,
            "progress": 0,
            "base_interval": args.base,
            "min_interval": 10,
            "curve": 1.8,
            "tier_cursor": 0,
            "theme": args.theme,
            "next_pulse_at": time.time()
        }
        save_state(state)
        print(f"Started task tracking on message {args.msg} with theme '{args.theme}'.")
        
    elif args.cmd == "update":
        state = load_state()
        if args.msg in state["tasks"]:
            task = state["tasks"][args.msg]
            if args.step is not None and args.total is not None:
                task["progress"] = int((args.step / args.total) * 100)
            elif args.progress is not None:
                task["progress"] = args.progress
            # Force immediate trigger if progress hits 100
            if task["progress"] >= 100:
                task["next_pulse_at"] = 0
            save_state(state)
            print(f"Task {args.msg} updated to {task['progress']}%.")
        else:
            print("Task not found.")
            
    elif args.cmd == "stop":
        state = load_state()
        if args.all:
            state["tasks"] = {}
            print("All tasks stopped.")
        elif args.msg and args.msg in state["tasks"]:
            del state["tasks"][args.msg]
            print(f"Task {args.msg} stopped.")
        save_state(state)
        
    elif args.cmd == "daemon":
        daemon()
