<picture><source media="(prefers-color-scheme: dark)" srcset="banner.svg"><img src="banner-light.svg" alt="Claude Code, in practice" width="100%"></picture>

[English](README.md) · [Français](README.fr.md)

# Claude Code, in practice

How one person runs Claude Code as the operating layer of a studio: films in post-production, research, mail, a fleet of machines. The page measures the method rather than the volume: sessions with a human and sessions that run alone, sub-agents, parallel work, which tools the agent calls, which models answer, and the guardrails that stop it from sending anything to a person without a human go.

<img src="monde.jpg" alt="image-monde" width="100%">

**Page:** https://ismael-joffroy-chandoutis.github.io/claude-code-in-practice/

Built by Ismaël Joffroy Chandoutis, artist and filmmaker, with Claude Code.

## What is measured

Monthly figures, completed months only, from the session logs of the main machine (June 2026 onwards):

- sessions with a human, scheduled or bot sessions, sub-agent sessions;
- sessions open at the same moment (median and busiest day of each month);
- tool calls by tool (all connectors grouped as MCP);
- share of replies by model family;
- permission mode of each message (bypassed, auto mode with a classifier, ask first);
- the sending gate's log: blocked attempts, approved sends, attempts to tamper with the lock;
- the number of entries in the silent-failure register.

Token volume and rank are fetched live from [viberank](https://www.viberank.app/profile/ismael-joffroy-chandoutis) on each visit. The cost there is an API-price equivalent, not what was paid.

## What never leaves the machine

The extractor reads metadata only: timestamp, model, token counts, tool names, whether a session is a sub-agent. It never reads message text. Project names, the hours of the day and the diagnostic built from the same data stay in `private/`, which is not in this repository. Before anything is written to `site/data/`, `scripts/update.sh` refuses to continue if it finds a path, an email address, an internal IP or any term from a local deny list.

## Run it on your own logs

```bash
scripts/update.sh            # computes site/data/*.json from ~/.claude/projects, pushes nothing
python3 -m http.server --directory site
```

`scripts/update.sh --push` commits and pushes the new aggregates; on the author's machine it runs on the 2nd of each month and publishes completed months only, so the data never shows which days or hours were worked.

## Notes

- [Five primitives, and the rule each incident left behind](always-on.md): the five primitives of Anthropic's "Building always-on agents" (November 2026), compared with this setup, one incident per rule.

## Licence

Code MIT. Text and charts CC BY 4.0.

---

State verified on 4 November 2026.

Ismaël Joffroy Chandoutis, 2026. Code under the [MIT](LICENSE) licence, texts and charts under CC BY 4.0.

By [Ismaël Joffroy Chandoutis](https://ismaeljoffroychandoutis.com).
