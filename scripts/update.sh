#!/bin/bash
# Recalcule les agrégats depuis les journaux locaux de Claude Code et publie site/data/*.json.
# Ne publie que des agrégats : aucun texte de message, aucun nom de projet, aucune personne.
# Usage : scripts/update.sh [--push]   (sans --push : calcule et contrôle, ne pousse rien)
set -euo pipefail
cd "$(dirname "$0")/.."
LOGS="${CLAUDE_PROJECTS_DIR:-$HOME/.claude/projects}"
GATE_LOG="${SEND_GATE_LOG:-$HOME/.claude/logs/send-gate.log}"
REGISTER="${SILENCE_REGISTER:-$HOME/.claude/docs/pannes-silencieuses.md}"
mkdir -p private site/data

# Un disque de journaux absent rendrait des zéros sans erreur : on vérifie qu'il y a de la matière.
n=$(/usr/bin/find "$LOGS/" -name "*.jsonl" 2>/dev/null | wc -l | tr -d ' ')
[ "$n" -gt 1000 ] || { echo "journaux introuvables ou trop peu nombreux ($n) dans $LOGS, rien publié" >&2; exit 2; }

nice -n 19 python3 scripts/extract.py "$LOGS" private/sessions-meta.jsonl 4 > private/extract.log
(cd private && CUTOFF="$(TZ=Europe/Paris date +%Y-%m)" python3 ../scripts/analyze.py sessions-meta.jsonl > /dev/null)

/usr/bin/grep -E "^20[0-9-]+ [0-9:]+ (BLOCK|ALLOW|ARM|BLOCK\(flag-touch\)) " "$GATE_LOG" \
  | /usr/bin/grep -v -E "sid=(t|t[0-9]|test[^ ]*) " | awk '{print substr($1,1,7), $3}' | sort | uniq -c \
  | awk '{print $2, $3, $1}' > private/send-gate-monthly.txt

python3 - "$REGISTER" <<'EOF'
import json, re, sys
import datetime
p = json.load(open("private/public.json"))
p.pop("heat_weekday_hour", None)          # heures de la journée : gardées privées
# Seuls les mois terminés sortent : un mois en cours recalculé chaque nuit trahirait les jours travaillés.
cur = datetime.datetime.now(__import__("zoneinfo").ZoneInfo("Europe/Paris")).strftime("%Y-%m")
p["months"] = [m for m in p["months"] if m["month"] < cur]
p["generated"] = datetime.date.today().strftime("%Y-%m")
p.pop("entrypoints", None); p.pop("permission_modes", None)
json.dump(p, open("site/data/practice.json", "w"), indent=1)
K = {"ALLOW": "Approved send (after a go)", "BLOCK": "Blocked", "BLOCK(flag-touch)": "Lock tampering"}
rows = [{"month": m, "kind": K[k], "count": int(n)} for m, k, n in (l.split() for l in open("private/send-gate-monthly.txt")) if k in K]
rows = [r for r in rows if r["month"] < cur]
json.dump({"source": "send-gate hook log, test sessions excluded", "months": rows}, open("site/data/guardrails.json", "w"), indent=1)
n = len(set(re.findall(r"SILENCE-\d{3}", open(sys.argv[1]).read())))
json.dump({"entries": n, "since": "Aug 2026", "patterns": 3}, open("site/data/silence.json", "w"))
EOF

# Contrôle de sortie : aucun motif sensible dans ce qui part.
if /usr/bin/grep -rqiE "/Users/|/Volumes/|@gmail|@icloud|tail[0-9a-f]{4}|100\.[0-9]+\.[0-9]+\.[0-9]+|${PRIVATE_TERMS:-^$}" site/data; then
  echo "motif sensible trouvé dans site/data, rien publié" >&2; exit 3
fi
echo "ok : $(python3 -c 'import json;t=json.load(open("site/data/practice.json"))["totals"];print(t["interactive_sessions"],"sessions humaines,",t["tool_calls"],"appels d outils")')"

if [ "${1:-}" = "--push" ]; then
  git add site/data && git diff --cached --quiet || { git commit -q -m "data: agrégats du $(date +%F)" && git push -q; }
fi
