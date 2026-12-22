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
  content-calendar.py check ARCHIVO.json        resumen exacto de un plan (totales, día de la semana, plazo) y problemas; sale con 1 si hay
  content-calendar.py style FECHA PIEZA         estilo visual que le toca a ese video
  content-calendar.py reset FECHA               borra lo acordado de ese día (vuelve a la semana normal)

Con --gate, due y todo no imprimen JSON: salen con 0 si hay trabajo y con 1 si no (para las corridas programadas).
Pieza: {"piece": "carrusel|reel|reel-demo|story", "time": "HH:MM"?, "pillar"?, "niche"?, "theme"?, "note"?, "promo"?, "style"?}

Estilo de los videos: config.json → video_styles (por defecto ["animado"]). Con ["animado", "realista"] se turnan: el de
cada pieza queda en su estado (`style`) y a la siguiente le toca el otro. Un "style" en el calendario manda sobre el turno.

Story de promoción: con config.json → promo_story en true, en un día con carrusel, reel o reel-demo la story promociona ese
post. No se investiga sola: viaja en el hilo y el estado del post (`with_story` en `due`) y sale `promo_story_offset_min`
minutos después (30). `"promo": false` en la story la deja como pieza independiente.
"""
import json
import os
import sys
from collections import Counter
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from home import CONFIG, HOME

CAL = HOME / "calendar.json"
STATE = HOME / "state"
PIECES = {"carrusel", "reel", "reel-demo", "story"}
WEEKDAYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
RESEARCH = CONFIG.get("research_days") or WEEKDAYS
LEAD = CONFIG.get("lead_days", {})
DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
POSTS = ("carrusel", "reel", "reel-demo")
ALL_STYLES = ("animado", "realista")
STYLES = [x for x in CONFIG.get("video_styles") or [] if x in ALL_STYLES] or ["animado"]
REPEAT_DAYS = 14
DEAD = {"expired", "done", "rejected", "cancelled"}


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


def day_post(pieces):
    return next((p for p in pieces if p.get("piece") in POSTS), None)


def is_promo(pieces, p):
    return bool(CONFIG.get("promo_story")) and p.get("piece") == "story" and p.get("promo") is not False and day_post(pieces) is not None


def promo_time(post, story):
    base = post.get("time") or CONFIG.get("publish", {}).get("default_time", "18:00")
    if story.get("time") and story["time"] > base:
        return story["time"]
    t = datetime.strptime(base, "%H:%M") + timedelta(minutes=CONFIG.get("promo_story_offset_min", 30))
    return t.strftime("%H:%M") if t.day == 1 else "23:59"


def is_video(day, p):
    return p.get("piece") in ("reel", "reel-demo") or (p.get("piece") == "story" and not is_promo(day, p))


def states():
    for f in sorted(STATE.glob("20*.json")):
        try:
            s = json.loads(f.read_text())
        except ValueError:
            continue
        if isinstance(s, dict) and s.get("prod_date") and s.get("piece"):
            yield s


def style_for(cal, d, piece):
    """El estilo que sigue al del último video antes de este, contando los del calendario que aún no tienen estado."""
    known = {(s["prod_date"], s["piece"]): s["style"] for s in states() if s.get("style") in ALL_STYLES and s.get("status") not in DEAD}
    if (d.isoformat(), piece) in known:
        return known[(d.isoformat(), piece)]

    def turn(last):
        return STYLES[(STYLES.index(last) + 1) % len(STYLES)] if last in STYLES else STYLES[0]

    past = [k for k in known if k[0] < d.isoformat()]
    last = known[max(past)] if past else None
    day = date.fromisoformat(max(past)[0]) + timedelta(days=1) if past else min(d, now().date())
    while day <= d:
        ps = pieces_for(cal, day)[0]
        for p in ps:
            if is_video(ps, p):
                last = known.get((day.isoformat(), p["piece"])) or p.get("style") or turn(last)
                if day == d and p["piece"] == piece:
                    return last
        day += timedelta(days=1)
    return turn(last)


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
        day = pieces_for(cal, d)[0]
        for p in day:
            if is_promo(day, p) or (STATE / f"{d.isoformat()}-{p['piece']}.json").exists() or research_deadline(d, p["piece"]) > t:
                continue
            entry = {"date": d.isoformat(), **p}
            if is_video(day, p):
                entry["style"] = style_for(cal, d, p["piece"])
            promo = next((s for s in day if is_promo(day, s)), None) if p is day_post(day) else None
            if promo:
                entry["with_story"] = {**{k: promo[k] for k in ("pillar", "note") if promo.get(k)}, "time": promo_time(p, promo)}
            out.append(entry)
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
        if p.get("style", "animado") not in ALL_STYLES:
            sys.exit(f"estilo desconocido: {p['style']} (válidos: {', '.join(ALL_STYLES)})")
    if len(set(names)) != len(names):
        sys.exit("un día no puede llevar dos piezas del mismo tipo")


def emit(items, gate):
    if gate:
        return 0 if items else 1
    print(json.dumps(items, ensure_ascii=False, indent=2))
    return 0


def line(cal, d):
    ps, src = pieces_for(cal, d)
    txt = ", ".join(f"story que promociona el {day_post(ps)['piece']}" if is_promo(ps, p) else
                    p["piece"] + (f" {p['time']}" if p.get("time") else "") + (f" [{p['theme']}]" if p.get("theme") else "")
                    + (f" ({style_for(cal, d, p['piece'])})" if len(STYLES) > 1 and is_video(ps, p) else "") for p in ps)
    return f"{d.isoformat()} {WEEKDAYS[d.weekday()]} ({src}): {txt or 'no se publica'}"


def day_label(d):
    return f"{DIAS[d.weekday()]} {d.day}"


def check(plan):
    days = {date.fromisoformat(k): ps for k, ps in sorted(plan["days"].items())}
    for ps in days.values():
        validate(ps)
    flat = [(d, p) for d, ps in days.items() for p in ps]
    print(f"total: {len(flat)} piezas")
    for field, name in (("piece", "formatos"), ("pillar", "pilares"), ("niche", "nichos")):
        print(f"{name}: " + ", ".join(f"{k} {n}" for k, n in Counter(p.get(field) or "sin definir" for _, p in flat).most_common()))
    if plan.get("deadline"):
        limit = datetime.fromisoformat(plan["deadline"])
        print(f"plazo: {day_label(limit.date())}, {limit:%H:%M}")
    for d, ps in days.items():
        print(f"{day_label(d)}: " + (" · ".join(
            f"story que promociona el {day_post(ps)['piece']}" if is_promo(ps, p) else f"{p['piece']} {p.get('time', 'SIN HORA')} [{p.get('theme', 'SIN TEMA')}]"
            for p in ps) or "no se publica"))
    used = [(date.fromisoformat(s["prod_date"]), (s.get("final") or {}).get("pain")) for s in states() if s.get("status") in ("published", "approved", "scheduled")]
    own = [(d, p) for d, p in flat if not is_promo(days[d], p)]
    problems = []
    for d, p in own:
        problems += [f"{day_label(d)} {p['piece']}: falta {field}" for field in ("time", "pillar", "niche", "theme") if not p.get(field)]
        theme = p.get("theme")
        hit = theme and next((u for u, pain in used if pain == theme and 0 <= (d - u).days <= REPEAT_DAYS and u not in days), None)
        if hit:
            problems.append(f"{day_label(d)} {p['piece']}: «{theme}» ya salió el {day_label(hit)}")
        if theme and any(o < d and q.get("theme") == theme for o, q in own):
            problems.append(f"{day_label(d)} {p['piece']}: «{theme}» se repite en otro día del plan")
    sales = Counter(d.isocalendar()[:2] for d, p in flat if p.get("pillar") in ("venta", "sales"))
    problems += [f"semana {w[1]}: {n} piezas de venta (máximo 1)" for w, n in sales.items() if n > 1]
    problems += [f"{day_label(d)}: {len(ps)} piezas (máximo 2)" for d, ps in days.items() if len(ps) > 2]
    print("\nPROBLEMAS:\n- " + "\n- ".join(problems) if problems else "\nsin problemas")
    return 1 if problems else 0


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
    elif cmd == "style" and len(args) == 3:
        print(style_for(cal, date.fromisoformat(args[1]), args[2]))
    elif cmd == "check" and len(args) == 2:
        return check(json.load(open(args[1])))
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
