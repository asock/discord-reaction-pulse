# CLAUDE.md — discord-reaction-pulse

## Project overview

**discord-reaction-pulse** is a dynamic-cadence Discord reaction skill for [OpenClaw](https://github.com/search?q=OpenClaw). It monitors Discord messages and applies emoji reactions at an adaptive rate, adjusting cadence based on channel activity, message context, and configured policies.

This is a greenfield project. The repository was initialized on 2026-04-14 and is in early development.

## Repository structure

```
discord-reaction-pulse/
├── CLAUDE.md          # This file — AI assistant guide
└── (project files TBD)
```

As the project grows, expect a structure along these lines:

```
discord-reaction-pulse/
├── src/               # Source code
├── tests/             # Test suite
├── config/            # Configuration files / templates
├── .github/           # CI/CD workflows
├── package.json       # (or pyproject.toml / Cargo.toml — TBD)
└── CLAUDE.md
```

## Development guidelines

### General conventions

- Keep commits small and focused with clear, descriptive messages.
- Prefer editing existing files over creating new ones to avoid file bloat.
- Do not add speculative abstractions, unused utilities, or features beyond what is requested.
- Do not add comments, docstrings, or type annotations to code you did not change.
- Only add error handling at system boundaries (user input, Discord API, external services) — trust internal code paths.

### Security

- **Never commit secrets** — Discord bot tokens, API keys, `.env` files, or credentials must stay out of version control.
- Validate and sanitize all external input (Discord message content, webhook payloads).
- Follow OWASP best practices; be mindful of injection risks when processing user-generated content from Discord.

### Git workflow

- Default branch: `main`
- Feature branches: use descriptive names (e.g., `feat/adaptive-cadence`, `fix/rate-limit-handling`).
- Always push with `git push -u origin <branch-name>`.
- Do not force-push to `main`.
- Do not amend published commits — create new commits instead.

### Testing

- Write tests for new functionality.
- Run the full test suite before pushing.
- Test both the golden path and edge cases for any feature work.

### Dependencies

- Pin dependency versions for reproducible builds.
- Evaluate new dependencies carefully — prefer well-maintained, minimal libraries.

## Key concepts

### Dynamic cadence

The core feature of this project. Rather than reacting to every message at a fixed rate, the system adapts its reaction frequency based on:

- **Channel activity** — higher traffic channels may get sampled rather than exhaustively processed.
- **Message context** — certain message patterns or content may warrant higher/lower reaction priority.
- **Rate limits** — respect Discord API rate limits and back off gracefully.
- **Configured policies** — administrators can tune cadence parameters.

### OpenClaw integration

This project is a skill/plugin for the OpenClaw platform. Follow OpenClaw's skill interface contracts and conventions when implementing the integration layer.

## Proposed toolchain (not yet chosen)

> The language/framework has not been selected. The options below are speculative — confirm with maintainers before scaffolding. Once chosen, replace this section with the actual commands and remove the alternatives.

### Option A — Python (discord.py)

- **Pros**: mature Discord library, fast iteration, easy to test cadence logic with `pytest` + `freezegun`.
- **Cons**: GIL can be limiting at very high message throughput; async semantics require care.
- **Scaffolding**:
  ```bash
  python -m venv .venv && source .venv/bin/activate
  pip install "discord.py>=2.3" "pydantic>=2" "python-dotenv"
  pip install --group dev pytest pytest-asyncio ruff mypy freezegun
  ```
- **Commands**: `pytest`, `ruff check .`, `ruff format .`, `mypy src`, `python -m discord_reaction_pulse`.

### Option B — TypeScript (discord.js)

- **Pros**: first-class Discord SDK, strong typing, large ecosystem.
- **Cons**: heavier build pipeline; Node version drift.
- **Scaffolding**:
  ```bash
  npm init -y
  npm install discord.js dotenv zod
  npm install -D typescript tsx vitest eslint @types/node
  npx tsc --init
  ```
- **Commands**: `npm test` (vitest), `npm run lint`, `npm run build`, `npm start`.

### Option C — Rust (serenity or twilight)

- **Pros**: best throughput/latency; strong guarantees for rate-limit handling.
- **Cons**: slowest iteration; heavier for contributors unfamiliar with async Rust.
- **Scaffolding**:
  ```bash
  cargo init --name discord_reaction_pulse
  cargo add serenity --features "client,gateway,rustls_backend,model"
  cargo add tokio --features "macros,rt-multi-thread"
  cargo add --dev tokio-test
  ```
- **Commands**: `cargo test`, `cargo clippy --all-targets -- -D warnings`, `cargo fmt`, `cargo run`.

**Recommendation**: default to **Option A (Python)** unless throughput benchmarks or OpenClaw's skill SDK dictate otherwise — it matches the project's iteration-heavy cadence-tuning workflow best.

## Proposed module layout (once scaffolded)

```
src/discord_reaction_pulse/      # (or src/ for TS, src/ for Rust)
├── __init__.py
├── __main__.py                  # Entry point; loads config, starts client
├── client.py                    # Discord client + event dispatch
├── cadence/
│   ├── __init__.py
│   ├── policy.py                # Policy definitions + loader
│   ├── scheduler.py             # Adaptive scheduler (token bucket / EWMA)
│   └── metrics.py               # Channel-activity tracking
├── reactions/
│   ├── __init__.py
│   ├── selector.py              # Chooses which emoji to apply
│   └── applier.py               # Wraps Discord add_reaction w/ rate-limit handling
├── openclaw/
│   ├── __init__.py
│   └── skill.py                 # OpenClaw skill interface implementation
└── config.py                    # Pydantic/zod/serde config schema
tests/
├── cadence/
├── reactions/
└── fixtures/
config/
└── example.toml                 # Sample policy + cadence tuning
```

Keep the cadence engine decoupled from the Discord client so it can be unit-tested with synthetic message streams.

## Proposed config schema (starting point)

```toml
# config/example.toml
[bot]
token_env = "DISCORD_BOT_TOKEN"   # Name of env var; never inline the token
intents   = ["guilds", "guild_messages", "message_content"]

[cadence.defaults]
min_interval_ms   = 250           # Floor between reactions per channel
max_interval_ms   = 60000         # Ceiling during quiet periods
target_rate_per_m = 6             # Desired reactions/minute at steady state
ewma_alpha        = 0.3           # Smoothing factor for activity estimator

[cadence.backoff]
on_rate_limit_ms  = 5000          # Initial backoff when Discord 429s
max_backoff_ms    = 300000        # Cap backoff growth

[[policies]]
name     = "default"
channels = ["*"]
emoji    = ["👀", "✅", "🔥"]

[[policies]]
name     = "high-signal"
channels = ["announcements", "releases"]
emoji    = ["🎉"]
priority = 10
```

Treat this as a strawman — revise once the cadence algorithm is pinned down.

## Commands reference

> Populated once the toolchain is chosen; see "Proposed toolchain" above for candidates.

```bash
# Replace with the chosen stack's commands:
# <test>    e.g. pytest / vitest / cargo test
# <lint>    e.g. ruff check . / npm run lint / cargo clippy
# <run>     e.g. python -m discord_reaction_pulse / npm start / cargo run
```

## Troubleshooting

- **Rate limit errors from Discord API**: Check cadence configuration; the system should automatically back off, but verify the backoff logic is engaged.
- **Bot not reacting**: Confirm the bot token is valid, the bot has `ADD_REACTIONS` permission in the target channel, and the reaction skill is enabled in OpenClaw.

## Notes for AI assistants

- Read files before modifying them.
- Do not create documentation files (README, etc.) unless explicitly asked.
- When the build/test toolchain is set up, always run tests after making changes.
- If the language/framework is not yet chosen, ask before assuming one.
- This CLAUDE.md should be updated as the project evolves — add build commands, architecture details, and conventions as they are established.
- The **Proposed toolchain**, **Proposed module layout**, and **Proposed config schema** sections are speculative scaffolding sketches. Do not treat them as decisions — confirm with maintainers before creating files from them, and delete each section once the real choice supersedes it.
