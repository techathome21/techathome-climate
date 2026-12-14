"""Pure, read-only aggregation of HVAC zone reports."""
ACTIONS = ("heating", "cooling", "drying", "fan", "defrosting", "preheating")
MODES = ("heat", "cool", "heat_cool", "auto", "dry", "fan_only")
METRICS = ("total", "enabled", "active", *ACTIONS, "idle", "off", "unavailable",
           "unknown_action", "mode", "status", "availability_percentage")

def summarize(rows):
    d = dict.fromkeys(("total", "enabled", "active", *ACTIONS, "idle", "off",
                       "unavailable", "unknown_action"), 0)
    modes = set()
    for mode, action in rows:
        d["total"] += 1
        if mode == "off":
            d["off"] += 1
        elif mode not in MODES:
            d["unavailable"] += 1
        else:
            d["enabled"] += 1
            modes.add(mode)
            if action in ACTIONS:
                d[action] += 1
                d["active"] += 1
            elif action in ("idle", "off"):
                d["idle"] += 1
            else:
                d["unknown_action"] += 1
    d["mode"] = ("mixed" if len(modes) > 1 else next(iter(modes)) if modes else
                 "off" if d["off"] else "unknown")
    d["availability_percentage"] = round(100*(d["total"]-d["unavailable"])/d["total"],1) if d["total"] else 0
    return d

def presentation(d):
    active = [a for a in ACTIONS if d[a]]
    labels = {"heating":("A aquecer","heat"), "cooling":("A arrefecer","cool"),
              "drying":("A desumidificar","dry"), "fan":("Ventilação","fan"),
              "defrosting":("A descongelar","idle"), "preheating":("Pré-aquecimento","heat")}
    mode = d["mode"]
    if not d["total"]:
        text,tone = "Sem zonas","neutral"
    elif d["unavailable"] == d["total"]:
        text,tone = "Indisponível","error"
    elif len(active) > 1:
        text,tone = "Atividade mista (" + " / ".join(labels[a][0] for a in active) + ")", "idle"
    elif active:
        text,tone = labels[active[0]]
    elif d["unknown_action"]:
        text,tone = {"heat":"Modo aquecimento","cool":"Modo arrefecimento",
                     "heat_cool":"Modo automático calor/frio","auto":"Modo automático",
                     "dry":"Modo desumidificação","fan_only":"Modo ventilação",
                     "mixed":"Modos mistos"}.get(mode,"Modo desconhecido"), "idle"
    elif d["idle"]:
        text,tone = {"heat":"Aquecimento em espera","cool":"Arrefecimento em espera",
                     "mixed":"Modos mistos em espera"}.get(mode,"Em espera"), "idle"
    else:
        text,tone = "Desligado","neutral"
    if d["unknown_action"]:
        text += f" · {d['unknown_action']} sem atividade confirmada"
    if 0 < d["unavailable"] < d["total"]:
        text += f" · {d['unavailable']} indisp."
    return text,tone
