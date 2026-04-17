# CLAUDE.md — discord-reaction-pulse

## Project overview

**discord-reaction-pulse** is a dynamic-cadence Discord reaction skill for OpenClaw. It monitors Discord messages and applies emoji reactions at an adaptive rate, adjusting cadence based on channel activity, message context, and configured policies.

This is a greenfield project. As of 2026-04-17 the repository contains only this `CLAUDE.md` — no source, tests, configuration, or tooling have been committed yet. The language, framework, and build system are still to be decided.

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

## Commands reference

> These will be populated as the project's build/test/run tooling is established.

```bash
# Placeholder — update when tooling is chosen
# npm test        / pytest / cargo test
# npm run lint    / ruff check / cargo clippy
# npm start       / python -m src / cargo run
```

## Troubleshooting

- **Rate limit errors from Discord API**: Check cadence configuration; the system should automatically back off, but verify the backoff logic is engaged.
- **Bot not reacting**: Confirm the bot token is valid, the bot has `ADD_REACTIONS` permission in the target channel, and the reaction skill is enabled in OpenClaw.

## Notes for AI assistants

- Read files before modifying them.
- Do not create documentation files (README, etc.) unless explicitly asked.
- When the build/test toolchain is set up, run tests after making changes.
- The language/framework is not yet chosen — ask before assuming one.
- Update this file as the project evolves: add build commands, architecture details, and conventions as they are established.
