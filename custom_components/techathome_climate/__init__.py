"""Tech@Home Climate — passive HVAC monitoring."""
from homeassistant.core import callback
from homeassistant.helpers import entity_registry as er, device_registry as dr, label_registry as lr
from homeassistant.helpers.event import async_track_state_change_event
from .model import summarize, presentation, METRICS

DOMAIN = "techathome_climate"
VERSION = "1.0.0"
PLATFORMS = ["sensor","binary_sensor"]

async def async_setup_entry(hass, entry):
    engine = Engine(hass, entry)
    entry.runtime_data = engine
    engine.refresh()
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    engine.start()
    entry.async_on_unload(entry.add_update_listener(reload_entry))
    return True

async def reload_entry(hass, entry):
    await hass.config_entries.async_reload(entry.entry_id)

async def async_unload_entry(hass, entry):
    if await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        entry.runtime_data.stop()
        return True
    return False

class Engine:
    def __init__(self,hass,entry):
        self.hass,self.entry_id = hass,entry.entry_id
        self.systems = {s["id"]:dict(s) for s in entry.options.get("systems",[])}
        self.rows,self.data,self.conflicts,self.labels = {},{},{},set()
        self.listeners,self.unsubs = [],[]
        self.pending = self.state_unsub = None
        self.stopped = False

    @callback
    def start(self):
        for event in ("entity_registry_updated","label_registry_updated","device_registry_updated","homeassistant_started"):
            self.unsubs.append(self.hass.bus.async_listen(event,self.schedule))
        self.refresh()

    @callback
    def stop(self):
        self.stopped = True
        for u in self.unsubs:
            u()
        if self.state_unsub:
            self.state_unsub()
        if self.pending:
            self.pending.cancel()
        self.listeners.clear()

    @callback
    def schedule(self,event):
        if event.event_type == "entity_registry_updated" and not event.data.get("entity_id","").startswith("climate."):
            return
        if not self.stopped and self.pending is None:
            self.pending = self.hass.loop.call_soon(self.refresh)

    @callback
    def cleanup(self):
        reg = er.async_get(self.hass)
        for e in list(er.async_entries_for_config_entry(reg,self.entry_id)):
            sid,sep,metric = e.unique_id.rpartition(":")
            allowed = METRICS if e.domain == "sensor" else ("active",) if e.domain == "binary_sensor" else ()
            if e.platform == DOMAIN and sep and sid not in self.systems and metric in allowed:
                reg.async_remove(e.entity_id)
        devices = dr.async_get(self.hass)
        for d in list(dr.async_entries_for_config_entry(devices,self.entry_id)):
            if d.config_entries != {self.entry_id} or d.connections or len(d.identifiers) != 1:
                continue
            domain,sid = next(iter(d.identifiers))
            if domain != DOMAIN:
                continue
            if sid not in self.systems:
                if not any(e.device_id == d.id for e in reg.entities.values()) and not any(x.via_device_id == d.id for x in devices.devices.values()):
                    devices.async_remove_device(d.id)
            else:
                name = "Tech@Home Climate - " + self.systems[sid]["name"]
                if d.name != name:
                    devices.async_update_device(d.id,name=name)

    @callback
    def refresh(self):
        self.pending = None
        if self.stopped:
            return
        self.cleanup()
        self.labels = {l.label_id for l in lr.async_get(self.hass).async_list_labels()}
        rows = {sid:[] for sid in self.systems}
        conflicts = {sid:[] for sid in self.systems}
        for e in er.async_get(self.hass).entities.values():
            if e.domain != "climate" or e.disabled_by is not None:
                continue
            matches = [sid for sid,s in self.systems.items() if s["label_id"] in self.labels and s["label_id"] in e.labels]
            if len(matches) == 1:
                rows[matches[0]].append(e.entity_id)
            elif len(matches) > 1:
                for sid in matches:
                    conflicts[sid].append(e.entity_id)
        old_ids = {e for ids in self.rows.values() for e in ids}
        new_ids = {e for ids in rows.values() for e in ids}
        if old_ids != new_ids or self.state_unsub is None:
            if self.state_unsub:
                self.state_unsub()
            self.state_unsub = async_track_state_change_event(self.hass,list(new_ids),self.state_changed) if new_ids else None
        self.rows,self.conflicts = rows,conflicts
        self.calculate()

    @callback
    def state_changed(self,event):
        old,new = event.data.get("old_state"),event.data.get("new_state")
        if old is None or new is None or old.state != new.state or old.attributes.get("hvac_action") != new.attributes.get("hvac_action"):
            self.calculate()

    @callback
    def calculate(self):
        data = {}
        for sid,ids in self.rows.items():
            rows = []
            for eid in ids:
                st = self.hass.states.get(eid)
                rows.append((st.state,st.attributes.get("hvac_action")) if st else ("unknown",None))
            data[sid] = summarize(rows)
        self.data = data
        for listener in tuple(self.listeners):
            listener()

    def view(self,sid):
        text,tone = presentation(self.data[sid])
        if self.systems[sid]["label_id"] not in self.labels:
            return "Etiqueta inexistente","error"
        if self.conflicts[sid]:
            text += f" · {len(self.conflicts[sid])} etiquetas em conflito"
            tone = "error"
        return text,tone
