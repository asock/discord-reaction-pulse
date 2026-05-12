---
name: discord-reaction-pulse
description: >
  Lets the OpenClaw host agent push contextually-relevant emoji reactions onto
  a target Discord message at a cadence that dynamically accelerates as the
  tracked project nears completion. Use this skill whenever the user asks the
  agent to "react on Discord", "pulse a reaction", "set project progress",
  "mark progress", "start the reaction pulse", "stop the pulse", "react faster",
  "react slower", "tag this project as <feat|bug|test|docs|ship>", or
  "show pulse status". Use this skill on any request to add a one-off Discord
  reaction, change the target message, or run the background reaction daemon.
---

# Discord Reaction Pulse v3 (Native Python Daemon)

Gives the host robot a heartbeat on Discord. Posts emoji reactions onto a
chosen message at an interval that compresses as project progress climbs
toward 100%, so the room can *feel* the project nearing the finish line.

*Upgraded from V1 Bash script to V3 Python daemon. V3 leverages native OpenClaw `message react` routing (no bot tokens needed), supports concurrent multi-task tracking, and enables step-based progress math.*

## Mental Model

```
   progress 0%        progress 50%        progress 100%
   slow drip          steady tap          rapid-fire
   ──┬──── 🌱 ────────┬─── 🔨 ────────────┬─ 🚀✅🎉🏁
     60 sec            24 sec               10 sec
```

The cadence is computed from the tracked progress value, NOT a wall-clock deadline. 

## V3 Architecture

```
~/.openclaw/memory/discord-pulse/
└── v3_state.json          # canonical JSON dictionary of all active tasks

discord-reaction-pulse/
├── SKILL.md               # this file
└── pulse_v3.py            # the core python daemon & CLI
```

## V3 State File (`v3_state.json`)

The state is a JSON object with a `tasks` dictionary. The dictionary keys are `message_id`s, meaning the daemon can track multiple projects in multiple channels simultaneously.

```json
{
  "tasks": {
    "1495206119608422471": {
      "target": "channel:1486062591175557302",
      "progress": 50,
      "base_interval": 15,
      "min_interval": 10,
      "curve": 1.8,
      "tier_cursor": 2,
      "theme": "hype",
      "next_pulse_at": 1713500000.0
    }
  }
}
```

## Cadence Formula

```python
p        = max(0, min(100, progress)) / 100.0
interval = max(min_int, int(min_int + (base - min_int) * math.pow(1 - p, curve)))
```

With `curve = 1.8` the interval shrinks faster than a straight linear ramp. Lower `curve` toward `1.0` for a soft, almost linear ramp.

## Themes & Emoji

The V3 daemon uses a dictionary of themes to match the context of the work.

| Theme      | 30% (Seedling) | 60% (Building) | 90% (Pushing) | 100% (Shipping) |
|------------|----------------|----------------|---------------|-----------------|
| `default`  | 🌱 💭 🧠 💡      | 🔨 ⚙️ 🛠️ 🏗️     | ⏳ 📈 🎯 🚧     | 🔥 🚀 ✅ 🎉 🏁    |
| `bugfix`   | 🔍 👀 🕵️        | 🩹 🔧 🔨       | 🧪 🔬 🩺      | ✅ 🐛 🗑️ 🎉      |
| `hype`     | 👀 🤫 🤭        | 🔥 📈 🌶️       | 🚨 🧨 🤯      | 🚀 💥 🎆 🏆      |

## CLI Commands (`pulse_v3.py`)

| Command                                                                 | Action                                              |
|-------------------------------------------------------------------------|-----------------------------------------------------|
| `start --target <c> --msg <m> [--base B] [--theme T]`                   | Track a new message target                          |
| `update --msg <m> --progress <0-100>`                                   | Hard-set progress for a tracked message             |
| `update --msg <m> --step <s> --total <t>`                               | Auto-calculate percentage from step/total fraction  |
| `stop --msg <m>`                                                        | Stop tracking a specific message                    |
| `stop --all`                                                            | Stop tracking all messages                          |
| `daemon`                                                                | Start the background worker loop                    |

## Universal Directives (Agent Instructions)
1. **Always use V3**: Never use `pulse.sh` or `pulse-ctl.sh` anymore. Only use `pulse_v3.py`.
2. **Channel Targeting**: When starting a pulse, you MUST format the target as `channel:<id>` or `user:<id>`, not a raw snowflake.
3. **Multi-step Execution**: When executing multi-step tasks for the user, use `pulse_v3.py update --msg <m> --step <s> --total <t>` to automatically drive the reaction speed-up as you work.
4. **No API Keys**: V3 uses `openclaw message react`. It does not need `DISCORD_BOT_TOKEN`.