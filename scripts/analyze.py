#!/usr/bin/env python3
# Agrège sessions-meta.jsonl en deux fichiers :
#   public.json  : agrégats sans nom de projet, sans titre, sans texte (candidat à la publication)
#   private.json : diagnostic (projets, nuits, erreurs), reste sur le disque
import json, os, sys, collections
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

PARIS = ZoneInfo("Europe/Paris")
src = sys.argv[1] if len(sys.argv) > 1 else "sessions-meta.jsonl"

def ts(s):
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(PARIS)
    except Exception:
        return None

def tool_family(name):
    if name.startswith("mcp__"):
        return "MCP"
    return name

C = collections.Counter
tools, tools_month, models_month = C(), collections.defaultdict(C), collections.defaultdict(C)
human_month, sessions_month, sub_month = C(), C(), C()
heat = [[0] * 24 for _ in range(7)]
tool_err, tool_res = 0, 0
versions, entry, perm = set(), C(), C()
api_err = C()
spans_by_day = collections.defaultdict(list)
proj_sessions, proj_human, night_month = C(), C(), C()
short_sessions, long_sessions, n_sessions, n_sub = 0, 0, 0, 0
mcp_servers = C()
days = set()
inter_month = C()
perm_month = collections.defaultdict(C)

# CUTOFF=AAAA-MM : on ne garde que les événements d'avant ce mois (mois terminés seulement).
CUTOFF = os.environ.get("CUTOFF", "")
for line in open(src):
    r = json.loads(line)
    ev = r.get("ev") or []
    if CUTOFF:
        ev = [e for e in ev if (t := ts(e.get("t") or "")) and t.strftime("%Y-%m") < CUTOFF]
    if not ev:
        continue
    times = [t for t in (ts(e["t"]) for e in ev) if t]
    if not times:
        continue
    start, end = min(times), max(times)
    is_sub = all(e.get("sc") for e in ev)
    mon = start.strftime("%Y-%m")
    eps = {e.get("ep") for e in ev if e.get("ep")}
    if not is_sub:
        inter_month[mon if ("cli" in eps or "claude-desktop" in eps) else "auto:" + mon] += 1
    if is_sub:
        n_sub += 1; sub_month[mon] += 1
    else:
        n_sessions += 1; sessions_month[mon] += 1
        proj_sessions[r["proj"]] += 1
        spans_by_day[start.date().isoformat()].append((start, end))
    nh = 0
    for e in ev:
        t = ts(e["t"])
        if not t:
            continue
        m = t.strftime("%Y-%m")
        days.add(t.date().isoformat())
        if e.get("v"): versions.add(e["v"])
        if e.get("ep"): entry[e["ep"]] += 1
        if e["k"] == "a":
            if e.get("m") and not e["m"].startswith("<"): models_month[m][e["m"]] += 1
            for tl in e.get("tl", []):
                tools[tool_family(tl)] += 1; tools_month[m][tool_family(tl)] += 1
                if tl.startswith("mcp__"): mcp_servers[tl.split("__")[1]] += 1
            if e.get("err"): api_err[str(e["err"])] += 1
        else:
            tool_res += e.get("tr", 0); tool_err += e.get("te", 0)
            if e.get("pm"): perm[e["pm"]] += 1
            if e.get("pm"): perm_month[m][e["pm"]] += 1
            if e.get("human") and not e.get("sc"):
                nh += 1; human_month[m] += 1
                heat[t.weekday()][t.hour] += 1
                if t.hour < 6: night_month[m] += 1
    if not is_sub:
        proj_human[r["proj"]] += nh
        if nh <= 2: short_sessions += 1
        if (end - start).total_seconds() > 6 * 3600: long_sessions += 1

# Sessions ouvertes en même temps : maximum par jour (balayage des intervalles).
def max_overlap(spans):
    pts = sorted([(s, 1) for s, _ in spans] + [(e, -1) for _, e in spans], key=lambda x: (x[0], x[1]))
    cur = best = 0
    for _, d in pts:
        cur += d; best = max(best, cur)
    return best
par_day = {d: max_overlap(s) for d, s in spans_by_day.items()}
par_month = collections.defaultdict(list)
for d, v in par_day.items():
    par_month[d[:7]].append(v)

months = sorted(set(sessions_month) | set(human_month))
public = {
    "generated": datetime.now(PARIS).isoformat(timespec="minutes"),
    "totals": {
        "sessions": n_sessions, "subagent_sessions": n_sub, "interactive_sessions": sum(v for k, v in inter_month.items() if not k.startswith("auto:")),
        "automated_sessions": sum(v for k, v in inter_month.items() if k.startswith("auto:")), "active_days": len(days),
        "human_prompts": sum(human_month.values()), "tool_calls": sum(tools.values()),
        "tool_error_rate": round(tool_err / tool_res, 4) if tool_res else None,
        "claude_code_versions": len(versions), "mcp_servers": len(mcp_servers),
        "max_parallel_sessions": max(par_day.values()) if par_day else 0,
    },
    "months": [{
        "month": m, "sessions": sessions_month[m], "subagent_sessions": sub_month[m],
        "human_prompts": human_month[m], "tool_calls": sum(tools_month[m].values()),
        "median_parallel": sorted(par_month[m])[len(par_month[m]) // 2] if par_month[m] else 0,
        "max_parallel": max(par_month[m]) if par_month[m] else 0,
        "models": dict(models_month[m].most_common(6)),
        "interactive_sessions": inter_month[m], "automated_sessions": inter_month["auto:" + m],
        "permission_modes": dict(perm_month[m]),
    } for m in months],
    "tools_top": tools.most_common(25),
    "heat_weekday_hour": heat,
    "entrypoints": dict(entry), "permission_modes": dict(perm),
}
private = {
    "projects_by_sessions": proj_sessions.most_common(60),
    "projects_by_human_prompts": proj_human.most_common(60),
    "night_prompts_by_month": dict(sorted(night_month.items())),
    "short_sessions_le2_prompts": short_sessions, "sessions_over_6h": long_sessions,
    "api_errors": dict(api_err), "mcp_servers": mcp_servers.most_common(40),
    "parallel_by_day": dict(sorted(par_day.items())),
}
json.dump(public, open("public.json", "w"), indent=1, ensure_ascii=False)
json.dump(private, open("private.json", "w"), indent=1, ensure_ascii=False)
print(json.dumps(public["totals"], indent=1))
