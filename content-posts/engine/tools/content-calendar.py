#!/usr/bin/env python3
"""Calendario de publicaciones acordado con el equipo.

La semana normal es config.json → calendar. Los días acordados viven en HOME/calendar.json y mandan sobre
la semana (lista vacía = ese día no se publica). La investigación y la producción siguen día a día: esto
solo dice QUÉ sale cada fecha.

  content-calendar.py show [DESDE] [HASTA]      calendario resuelto, un día por línea (por defecto 14 días)
  content-calendar.py pieces FECHA              piezas de ese día en JSON
  content-calendar.py due [--today FECHA]       piezas que la investigación debe abrir HOY (sin estado todavía)
  content-calendar.py todo [--today FECHA]      estados que la producción debe tomar HOY
  content-calendar.py set FECHA ARCHIVO.json    reemplaza las piezas de un día (lista JSON; [] = no publicar)
  content-calendar.py apply ARCHIVO.json        aplica un plan: {"plan": id, "agreed_by": ..., "days": {FECHA: [piezas]}}
  content-calendar.py reset FECHA               borra lo acordado de ese día (vuelve a la semana normal)

Con --gate, due y todo no imprimen JSON: salen con 0 si hay trabajo y con 1 si no (para las corridas programadas).
Pieza: {"piece": "carrusel|reel|reel-demo|story", "time": "HH:MM"?, "pillar"?, "niche"?, "theme"?, "note"?}
"""
import json
import os
import sys
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from home import CONFIG, HOME

CAL = HOME / "calendar.json"
STATE = HOME / "state"
PIECES = {"carrusel", "reel", "reel-demo", "story"}
WEEKDAYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
RESEARCH = CONFIG.get("research_days") or WEEKDAYS
LEAD = CONFIG.get("lead_days", {})


def load():
    return json.loads(CAL.read_text()) if CAL.exists() else {"days": {}}


def save(cal):
    tmp = CAL.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(cal, ensure_ascii=False, indent=2) + "\n")
    os.replace(tmp, CAL)


def now():
    tz = CONFIG.get("timezone")
    return datetime.now(ZoneInfo(tz)) if tz else datetime.now()


def pieces_for(cal, d):
    agreed = cal.get("days", {}).get(d.isoformat())
    if agreed is not None:
        return agreed["pieces"], "acordado"
    week = CONFIG.get("calendar", {}).get(WEEKDAYS[d.weekday()], [])
    return [dict(p) if isinstance(p, dict) else {"piece": p} for p in week], "semanal"


def is_research_day(d):
    return WEEKDAYS[d.weekday()] in RESEARCH


def research_deadline(d, piece):
    """Último día de investigación que todavía llega a tiempo para publicar `piece` el día `d`."""
    latest = d - timedelta(days=LEAD.get(piece, LEAD.get("default", 1)))
    if isinstance(RESEARCH, dict):  # formato viejo: {"mon": ["tue", "wed"]}, el lunes investiga martes y miércoles
        for i in range(1, 8):
            r = d - timedelta(days=i)
            if WEEKDAYS[d.weekday()] in RESEARCH.get(WEEKDAYS[r.weekday()], []):
                return min(r, latest)
    for i in range(7):
        if is_research_day(latest - timedelta(days=i)):
            return latest - timedelta(days=i)
    return latest


def due(cal, t):
    horizon = 8 + max([LEAD.get(p, LEAD.get("default", 1)) for p in PIECES])
    out = []
    for i in range(1, horizon + 1):
        d = t + timedelta(days=i)
        for p in pieces_for(cal, d)[0]:
            if not (STATE / f"{d.isoformat()}-{p['piece']}.json").exists() and research_deadline(d, p["piece"]) <= t:
                out.append({"date": d.isoformat(), **p})
    return out


def todo(t):
    out = []
    for f in sorted(STATE.glob("*.json")):
        try:
            s = json.loads(f.read_text())
        except ValueError:
            continue
        late = s.get("prod_date") and s["prod_date"] <= t.isoformat()
        if s.get("status") == "producing" or (late and s.get("status") in ("chosen", "awaiting_choice", "awaiting_recording")):
            out.append(f.stem)
    return out


def validate(pieces):
    if not isinstance(pieces, list):
        sys.exit("las piezas de un día son una lista")
    names = [p.get("piece") if isinstance(p, dict) else None for p in pieces]
    for p, name in zip(pieces, names):
        if name not in PIECES:
            sys.exit(f"pieza desconocida: {p} (válidas: {', '.join(sorted(PIECES))})")
        if "time" in p:
            try:
                datetime.strptime(p["time"], "%H:%M")
            except ValueError:
                sys.exit(f"hora inválida: {p['time']} (HH:MM)")
    if len(set(names)) != len(names):
        sys.exit("un día no puede llevar dos piezas del mismo tipo")


def emit(items, gate):
    if gate:
        return 0 if items else 1
    print(json.dumps(items, ensure_ascii=False, indent=2))
    return 0


def line(cal, d):
    ps, src = pieces_for(cal, d)
    txt = ", ".join(p["piece"] + (f" {p['time']}" if p.get("time") else "") + (f" [{p['theme']}]" if p.get("theme") else "") for p in ps)
    return f"{d.isoformat()} {WEEKDAYS[d.weekday()]} ({src}): {txt or 'no se publica'}"


def main(argv):
    gate = "--gate" in argv
    t = now().date()
    if "--today" in argv:
        i = argv.index("--today")
        t = date.fromisoformat(argv[i + 1])
        del argv[i:i + 2]
    args = [a for a in argv if a != "--gate"]
    cmd = args[0] if args else "show"
    cal = load()
    stamp = now().isoformat(timespec="minutes")
    if cmd == "show":
        start = date.fromisoformat(args[1]) if len(args) > 1 else t
        end = date.fromisoformat(args[2]) if len(args) > 2 else start + timedelta(days=13)
        for i in range((end - start).days + 1):
            print(line(cal, start + timedelta(days=i)))
    elif cmd == "pieces" and len(args) == 2:
        print(json.dumps(pieces_for(cal, date.fromisoformat(args[1]))[0], ensure_ascii=False))
    elif cmd == "due":
        return emit(due(cal, t), gate)
    elif cmd == "todo":
        return emit(todo(t), gate)
    elif cmd == "set" and len(args) == 3:
        day = date.fromisoformat(args[1])
        pieces = json.load(open(args[2]))
        validate(pieces)
        cal.setdefault("days", {})[day.isoformat()] = {"pieces": pieces, "set_at": stamp}
        save(cal)
        print(line(cal, day))
    elif cmd == "apply" and len(args) == 2:
        plan = json.load(open(args[1]))
        for k, ps in plan["days"].items():
            date.fromisoformat(k)
            validate(ps)
        for k, ps in plan["days"].items():
            cal.setdefault("days", {})[k] = {"pieces": ps, "plan": plan.get("plan"), "agreed_by": plan.get("agreed_by"), "set_at": stamp}
        save(cal)
        print(f"plan {plan.get('plan')}: {len(plan['days'])} día(s) en el calendario")
    elif cmd == "reset" and len(args) == 2:
        cal.get("days", {}).pop(args[1], None)
        save(cal)
        print(line(cal, date.fromisoformat(args[1])))
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
