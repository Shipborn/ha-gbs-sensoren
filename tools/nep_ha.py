"""Nep-Home Assistant voor lokaal testen van de app (poort 8123). Nodig: pip install jinja2.

Start de app met HA_API=http://127.0.0.1:8123/api SUPERVISOR_API=http://127.0.0.1:8123 SUPERVISOR_TOKEN=test.
GET /test/log toont de ontvangen aanroepen; POST /test/zet {entity_id, state} zet een status.
/api/template voert de template echt uit (Jinja-sandbox), met nagemaakte HA-functies.
"""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from types import SimpleNamespace

from jinja2.sandbox import ImmutableSandboxedEnvironment

SLOTS = ["i1", "i2", "i3", "a1", "a2", "a3", "a4"]
STATES = {}
for _i in SLOTS:
    STATES[f"input_select.gbs_{_i}_locatie"] = {"state": "Niet geplaatst", "attributes": {}}
    STATES[f"input_text.gbs_{_i}_toelichting"] = {"state": "", "attributes": {}}
STATES["input_select.gbs_i1_locatie"]["state"] = "Deur"
STATES["input_select.gbs_a2_locatie"]["state"] = "Deur"
LOG = []
APPARATEN, VAN = {}, {}
EENHEID = {"temperature": "°C", "humidity": "%", "atmospheric_pressure": "hPa", "pressure": "hPa", "battery": "%"}


def apparaat(d, naam, model, gebied, **sensoren):
    APPARATEN[d] = {"name": naam, "name_by_user": None, "manufacturer": "SONOFF", "model": model, "gebied": gebied}
    for eid, (klasse, waarde) in sensoren.items():
        eid = "sensor." + eid
        VAN[eid] = d
        STATES[eid] = {"state": waarde, "attributes": {"device_class": klasse, "unit_of_measurement": EENHEID[klasse]}}


for n in (1, 2):
    apparaat(f"sonde{n}", f"Sonde {n}", "IP65 sonde", "", **{
        f"0xsonde{n}_temperature": ("temperature", f"{3 + n}.5"), f"0xsonde{n}_battery": ("battery", "90")})
apparaat("air1", "AirGuard <1> & \"x\"", "AirGuard", "Ruim",
         air1_device_temperature=("temperature", "40"), air1_temperature=("temperature", "21.3"),
         air1_humidity=("humidity", "55"), air1_luchtdruk=("atmospheric_pressure", "1013"), air1_battery=("battery", "80"))
apparaat("telefoon", "Telefoon", "", "", telefoon_battery=("battery", "50"))
# IFM: vaste entiteiten (sensor.ifm_al2384temp2 ontbreekt bewust)
STATES["sensor.ifm_al2384temp1"] = {"state": "4.2", "attributes": {"device_class": "temperature", "unit_of_measurement": "°C"}}
STATES["sensor.ifm_ldh_temperature"] = {"state": "18.9", "attributes": {"device_class": "temperature", "unit_of_measurement": "°C"}}
STATES["sensor.ifm_ldh_humidity"] = {"state": "61", "attributes": {"device_class": "humidity", "unit_of_measurement": "%"}}
STATES["sensor.zonder_apparaat"] = {"state": "9", "attributes": {"device_class": "temperature"}}
STATES["sensor.zonder_klasse"] = {"state": "x", "attributes": {}}


def render(tekst):
    env = ImmutableSandboxedEnvironment()
    env.filters["to_json"] = json.dumps
    env.globals.update(
        states=SimpleNamespace(sensor=[SimpleNamespace(entity_id=k, **v) for k, v in STATES.items() if k.startswith("sensor.")]),
        device_id=VAN.get,
        device_attr=lambda d, a: APPARATEN[d].get(a),
        area_name=lambda d: APPARATEN[d]["gebied"] or None)
    return env.from_string(tekst).render()


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def antw(self, data, code=200):
        b = data.encode() if isinstance(data, str) else json.dumps(data).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        if self.path == "/api/states":
            return self.antw([{"entity_id": k, **v} for k, v in STATES.items()])
        if self.path.startswith("/api/states/") and self.path[12:] in STATES:
            return self.antw({"entity_id": self.path[12:], **STATES[self.path[12:]]})
        if self.path == "/test/log":
            return self.antw({"log": LOG})
        self.send_error(404)

    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0)
        data = json.loads(self.rfile.read(n) or b"{}")
        if self.path == "/test/zet":
            if data["state"] is None:
                STATES.pop(data["entity_id"], None)
            else:
                STATES.setdefault(data["entity_id"], {"attributes": {}})["state"] = data["state"]
            return self.antw([])
        if self.path == "/api/template":
            return self.antw(render(data["template"]))
        LOG.append([self.path, data])
        # Net als HA: een onbekende entiteit geeft gewoon 200
        if data.get("entity_id") in STATES:
            if self.path.endswith("/select_option"):
                STATES[data["entity_id"]]["state"] = data["option"]
            if self.path.endswith("/set_value"):
                STATES[data["entity_id"]]["state"] = data["value"]
        self.antw({"result": "ok"} if self.path == "/core/check" else [])


ThreadingHTTPServer(("127.0.0.1", 8123), H).serve_forever()
