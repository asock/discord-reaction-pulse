#!/usr/bin/env python3
import sys, os, time, json, math, subprocess, argparse

STATE_FILE = os.path.expanduser("~/.openclaw/memory/discord-pulse/v2_state.json")

BANDS = [
    (25, 'seedling',  ['🌱', '💭', '🧠', '💡']),
    (50, 'building',  ['🔨', '⚙️', '🛠️', '🏗️']),
    (75, 'pushing',   ['⏳', '📈', '🎯', '🚧']),
    (95, 'crunching', ['🔥', '⚡', '💪', '✨']),
    (101,'shipping',  ['🚀', '✅', '🎉', '🏁'])
]

def load_state():
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, 'r') as f:
            return json.load(f)
    return {
        "target": None,
        "message_id": None,
        "progress": 0,
        "base_interval": 60,
        "min_interval": 10,
        "curve": 1.8,
        "tier_cursor": 0,
        "active": False
    }

def save_state(state):
    with open(STATE_FILE, 'w') as f:
        json.dump(state, f, indent=2)

def calc_interval(progress, base, min_int, curve):
    p = max(0, min(100, progress)) / 100.0
    return int(min_int + (base - min_int) * math.pow(1 - p, curve))

def get_emoji(progress, cursor):
    for limit, name, emojis in BANDS:
        if progress < limit:
            return emojis[cursor % len(emojis)]
    return '🚀'

def react(target, msg_id, emoji):
    cmd = [
        "openclaw", "message", "react",
        "--channel", "discord",
        "--target", target,
        "--message-id", msg_id,
        "--emoji", emoji
    ]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def daemon():
    while True:
        state = load_state()
        if not state.get("active") or not state.get("target"):
            time.sleep(5)
            continue
            
        progress = state["progress"]
        emoji = get_emoji(progress, state["tier_cursor"])
        interval = calc_interval(progress, state["base_interval"], state["min_interval"], state["curve"])
        
        # Fire reaction
        print(f"Pulsing {emoji} at {progress}% (Next in {interval}s)")
        react(state["target"], state["message_id"], emoji)
        
        # Advance cursor
        state["tier_cursor"] += 1
        save_state(state)
        
        if progress >= 100:
            print("Reached 100%. Shutting down pulse.")
            state["active"] = False
            save_state(state)
            break
            
        time.sleep(interval)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="cmd")
    
    start_p = subparsers.add_parser("start")
    start_p.add_argument("--target", required=True)
    start_p.add_argument("--msg", required=True)
    start_p.add_argument("--base", type=int, default=60)
    
    update_p = subparsers.add_parser("update")
    update_p.add_argument("progress", type=int)
    
    subparsers.add_parser("daemon")
    subparsers.add_parser("stop")
    
    args = parser.parse_args()
    
    if args.cmd == "start":
        state = load_state()
        state.update({
            "target": args.target,
            "message_id": args.msg,
            "progress": 0,
            "base_interval": args.base,
            "tier_cursor": 0,
            "active": True
        })
        save_state(state)
        print(f"Target set to {args.target} / {args.msg}. Ready to pulse.")
        
    elif args.cmd == "update":
        state = load_state()
        state["progress"] = args.progress
        save_state(state)
        print(f"Progress updated to {args.progress}%.")
        
    elif args.cmd == "stop":
        state = load_state()
        state["active"] = False
        save_state(state)
        print("Pulse stopped.")
        
    elif args.cmd == "daemon":
        daemon()
