[English](always-on.md) · [Français](always-on.fr.md)

# Five primitives, and the rule each incident left behind

On 13 November 2026, Anthropic published ["Building always-on agents"](https://claude.com/blog/building-always-on-agents) (William Hu). According to the article, an "always-on" agent is a series of brief runs separated by long idle periods, which keeps its state and acts without supervision. It rests on five primitives: an event inbox, timers, memory, permissions and an outbox.

This page takes those five primitives and compares them with the setup this repository describes: a film studio where Claude Code runs day and night, across several machines, since June 2026. Every rule in the setup has a date and an incident behind it. Incidents are described without names of people or projects.

## 1. Outbox: nothing goes to a person without a go

This is the most worked-on primitive here, because it is the only one whose mistakes cannot be taken back. The article advises to "start quiet and then earn more of the user's attention over time". The setup added five rules, one per incident.

- **The go names the act.** In September, a two-word message that referred to a work stream was read as approval to send an email with the same name, and the email went to six people unread. Since then, only the phrase "go envoi \<name\>" arms a send.
- **A scheduled send is idempotent.** In July, the same message went out three times. Since then, a flag is set on the first success and any resend is refused while it exists.
- **A dry run cannot send.** In October, two supposed dry runs went out for real, because the dry-run mode depended on an environment variable that was wiped at launch. Since then, a script sends only when it receives the argument `--envoi-reel`.
- **A delayed text re-reads the inbox before it leaves.** In September, a text was written at noon and approved at 3 pm, while the recipient had written in between. Since then, a freshness guard looks for any message from the recipient, and from the organisations named, that arrived after arming. If it finds one, the script holds back and says so.
- **The pace is the recipient's.** In September, four emails went out in twelve hours to relatives going through a hard time. Since then, the rule is one send per day at most to the same person, and that send carries the state of the matter rather than the latest finding.

The sending gate's log is published monthly on the [page](https://ismael-joffroy-chandoutis.github.io/claude-code-in-practice/). November 2026: 272 sends approved after a go, 66 attempts blocked.

## 2. Permissions: what needs a human, and nothing else

The article: "Permissions are where always-on agents carry the most risk".

Here, auto mode runs with a classifier. A short list of acts requires a named go: a send to a person, a deletion, a data copy, a paid API, a filing with a funding body. Everything else happens without asking.

- **A data copy is an act.** In November, a delegated session started a copy announced as 29 GB, which wrote 1,950 GB to a backup disk. Since then, a delegated session never copies or moves data without a go, whatever its brief says. The expected amount is announced before, then checked during and at the end.
- **The night prepares.** Night sessions run without sending tools, each with a single folder to write in.

Still missing: the tool call deferred by a hook that the article describes. The action waits, an approval card opens, and the answer comes back as an event. Here, the session stops and notifies the phone. That took a rule too: in August, a session waiting for an answer raised no alert at all, because the notification was tied to a tool call and not to the "waiting" state.

## 3. Timers: check the effect

Scheduled tasks run under launchd, with scripts and logs in the home folder, and under `/loop` inside sessions.

- **A loaded label proves nothing.** A task can appear in `launchctl list` and never execute. Before a scheduled send is left alone, it is triggered by hand with a fake flag, and the log has to show that it refused.
- **A script that disarms itself dies at that moment.** In September, a script called `launchctl bootout` on its own label before cleaning up. Since then, cleanup comes first and disarming comes last.
- **A session task dies with the session.** In October, an email scheduled by a task inside a session never went out. The approval had expired by the set time, the session was closed, and nothing reported it. Since then, a delayed send goes through the mail service's native scheduling, or through a launchd script with a freshness guard.

## 4. Memory: one file per fact, one commit per change

The article advises keeping only "what the agent can't look up again". Memory follows the same rule: one file per fact, a one-line index entry per file, and nothing that the code or git history already says.

- **What is not committed can vanish.** In November, an automatic sync set uncommitted files aside before pulling, and dropped them at the first conflict: a fix disappeared within ten minutes. Since then, editing a configuration file and committing it are a single step.
- **An unmounted disk erases memory without saying so.** In September, an hour went into chasing a tool failure, while the disk holding memory and projects had come unmounted. The symbolic links were dead, and each tool reported it with a misleading error. Since then, the mount is checked before debugging the software.

## 5. Event inbox: the missing primitive

The article proposes a single durable queue: webhooks, scheduled tasks and jobs write to it, and one worker reads it, batching pending events. There is none here. Mail, messaging apps, GitHub and the calendar are each read by their own script, at their own pace.

Several incidents come from this. In September, an important voice note and an email sat unread for six days, because keyword searches did not catch them. In November, a reply watch stopped at 7:45 am, and the reply arrived at 8:23. A single queue would have shown both events in one place.

## What the article does not name: silence

The article considers that a crash can lose an event. Here, the most frequent failure is an automation that does nothing and does not say so. A notification script run outside a session returned a success code while all its channels were off. A watch stopped before the reply. A task existed and never executed.

Since August 2026, each of these cases carries the word "silent" and goes into a register: 148 entries to date, grouped into three patterns:
- the launch is checked, not the effect;
- the implicit context is never tested as absent;
- the silence of "nothing to do" looks like the silence of "I failed".

Every automation goes through one question: if it does nothing, what do we see? If the answer is "nothing", the fix is to create the signal.

---

State as of 13 December 2026. Text under CC BY 4.0.
