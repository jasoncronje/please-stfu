# Please STFU

![Before and after](assets/before-after.png)

A Claude Code output style. Built for ADHD brains, useful for anyone tired of walls of text.

It changes how Claude talks, not what it does:

- The result comes first, in one bold sentence.
- Under 60 words before any questions. No rambling, tangents or filler.
- Questions go last: at most 2, each with Claude's recommended pick.
- Warnings, risks and exact numbers are never cut.
- `## All done` marks when you can close the chat.

Say "more" or "details" any time to get the full version. Asking to explain, review or plan lifts the word limit.

## Install

### From your terminal

```sh
claude plugin marketplace add jasoncronje/please-stfu
claude plugin install please-stfu@please-stfu
```

Then turn the style on in `~/.claude/settings.json`:

```json
"outputStyle": "please-stfu:Please STFU"
```

### Inside Claude Code

Type these in the chat prompt:

```
/plugin marketplace add jasoncronje/please-stfu
/plugin install please-stfu@please-stfu
/output-style please-stfu:Please STFU
```

If you add the marketplace from the `/plugin` menu instead, type only `jasoncronje/please-stfu` in the "Marketplace source" box.

Plugin styles get the plugin name as a prefix, so the style is `please-stfu:Please STFU`. It applies from your next session.

## Make it yours

Edit `plugins/please-stfu/output-styles/please-stfu.md` in your own fork. The numbers to tune:

- `Under 60 words` in Length
- `At most 2 items` in Needs you
- `4+ items` for when tables are allowed

## Other agents

The style is plain Markdown after the frontmatter, and it names no Claude-only features. To use it with another agent, strip the frontmatter and add the rest to that agent's global instructions file (for example `AGENTS.md`).

## License

MIT
