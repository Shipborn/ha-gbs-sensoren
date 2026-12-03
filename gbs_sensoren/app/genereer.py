"""Maakt het HA-package en het dashboard voor de GBS-sensoren uit de locatielijst.

Namen gaan altijd via json.dumps de YAML in: een JSON-string is ook een geldige
YAML-string en een geldige Jinja-string.
"""
import json
import re
import unicodedata

# IFM via de IO-Link-master AL2384: vaste entiteiten, niet te koppelen in het paneel
IFM_ENTITEITEN = {
    "i1": {"temperature": "sensor.ifm_al2384temp1"},
    "i2": {"temperature": "sensor.ifm_al2384temp2"},
    "i3": {"temperature": "sensor.ifm_ldh_temperature", "humidity": "sensor.ifm_ldh_humidity"},
}
IFM = list(IFM_ENTITEITEN)
AIRGUARDS = ["a1", "a2", "a3", "a4"]  # SONOFF AirGuard TH Pressure
ALLE = IFM + AIRGUARDS

NIET_GEPLAATST = "Niet geplaatst"
STANDAARD_LOCATIES = [
    NIET_GEPLAATST,
    "Binnen voorzijde",
    "Binnen midden",
    "Binnen achterzijde",
    "Plafond",
    "Vloer",
    "Koelunit inblaas",
    "Koelunit retour",
    "Deur",
    "Buiten",
    "Technische ruimte",
]

ATTRIBUUT = {"temperature": "temperatuur", "humidity": "luchtvochtigheid",
             "pressure": "luchtdruk", "battery": "batterij"}

NAAM_RE = re.compile(r"^[\w .,()/&+'\-]{1,40}$")


def slug(naam):
    s = unicodedata.normalize("NFKD", naam).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")


def soort(i):
    if i in IFM:
        return "IFM LDH (temperatuur + vocht)" if "humidity" in IFM_ENTITEITEN[i] else "IFM AL2384 temperatuur"
    return "AirGuard TH Pressure"


def metingen(i):
    """Metingen van een sensorplek, in de volgorde van de tegels."""
    if i in IFM:
        return list(IFM_ENTITEITEN[i])
    return ["temperature", "humidity", "pressure", "battery"]


def entiteit(koppeling, i, meting):
    """Entity-id van een meting: vast (IFM), gekoppeld, anders de standaardnaam.

    Is een apparaat gekoppeld maar mist het deze meting, dan None (geen tegel)."""
    if i in IFM:
        return IFM_ENTITEITEN[i].get(meting)
    if i in koppeling:
        return koppeling[i]["entiteiten"].get(meting)
    return f"sensor.gbs_{i}_{meting}"


def q(s):
    return json.dumps(s, ensure_ascii=False)


def foto_url(naam, versies):
    s = slug(naam)
    return f"/local/sensorlocaties/{s}.jpg?v={versies.get(s, 0)}"


# ------------------------------------------------------------------ package
def package(locaties, versies, koppeling):
    p = ["""# =====================================================================
#  GBS sensoren – package (gemaakt door de app "GBS Sensoren")
#  Niet hier wijzigen: de app schrijft dit bestand opnieuw.
#  Locaties en sensoren beheer je in het paneel "GBS Beheer".
#
#  IFM (vast): I1 = sensor.ifm_al2384temp1, I2 = sensor.ifm_al2384temp2,
#              I3 = sensor.ifm_ldh_temperature + sensor.ifm_ldh_humidity
#  4x SONOFF AirGuard TH Pressure (temp / vocht / luchtdruk) -> A1..A4
#  AirGuard niet gekoppeld in het paneel = sensor.gbs_<id>_{temperature,humidity,pressure,battery}
# =====================================================================

lovelace:
  dashboards:
    gbs-sensoren:
      mode: yaml
      title: GBS Sensoren
      icon: mdi:thermometer-lines
      show_in_sidebar: true
      filename: dashboards/gbs_sensoren.yaml

input_select:
  gbs_actieve_sensor:
    name: "GBS – sensor die je nu plaatst"
    icon: mdi:cursor-default-click
    options: [""" + ", ".join(q(i.upper()) for i in ALLE) + "]\n"]
    for n, i in enumerate(ALLE):
        p.append(f"""  gbs_{i}_locatie:
    name: "GBS {i.upper()} – locatie"
    icon: {"mdi:thermometer-probe" if i in IFM else "mdi:home-thermometer"}
""")
        if n == 0:
            p.append("    options: &locatie_opties\n")
            p += [f"      - {q(l)}\n" for l in locaties]
        else:
            p.append("    options: *locatie_opties\n")

    p.append("\ninput_text:\n")
    for i in ALLE:
        p.append(f"""  gbs_{i}_toelichting:
    name: "GBS {i.upper()} – toelichting plaatsing"
    icon: mdi:text
    max: 255
""")

    p.append("""
script:
  gbs_locatie_toewijzen:
    alias: "GBS – locatie toewijzen aan actieve sensor"
    icon: mdi:map-marker-check
    mode: queued
    fields:
      locatie:
        name: Locatie
        required: true
        selector:
          text:
    sequence:
      - action: input_select.select_option
        target:
          entity_id: "input_select.gbs_{{ states('input_select.gbs_actieve_sensor') | lower }}_locatie"
        data:
          option: "{{ locatie }}"
      - action: persistent_notification.create
        data:
          notification_id: gbs_locatie_toegewezen
          title: "Sensor geplaatst"
          message: "{{ states('input_select.gbs_actieve_sensor') }} staat nu op: {{ locatie }}"

template:
  - sensor:
""")
    kaart = "{" + ", ".join(f"{q(l)}: {q(foto_url(l, versies))}" for l in locaties) + "}"
    standaard = q(foto_url(NIET_GEPLAATST, versies))
    for i in ALLE:
        attrs = [
            ("soort", q(soort(i))),
            ("toelichting", f"\"{{{{ states('input_text.gbs_{i}_toelichting') }}}}\""),
        ]
        for m in metingen(i):
            e = entiteit(koppeling, i, m)
            if e:
                attrs.append((ATTRIBUUT[m], f"\"{{{{ states('{e}') }}}}\""))
        a = "".join(f"          {k}: {v}\n" for k, v in attrs)
        p.append(f"""      # {i.upper()}: state = gekozen locatie, picture = foto van die locatie
      - name: "GBS {i.upper()} plaatsing"
        unique_id: gbs_{i}_plaatsing
        icon: mdi:map-marker
        state: "{{{{ states('input_select.gbs_{i}_locatie') }}}}"
        picture: >-
          {{% set fotos = {kaart} %}}{{{{ fotos.get(states('input_select.gbs_{i}_locatie'), {standaard}) }}}}
        attributes:
{a}""")
    return "".join(p)


# ---------------------------------------------------------------- dashboard
def _sensor_sectie(i, koppeling, locaties, versies):
    # picture-entity gebruikt de entity_picture van een gewone sensor niet: zonder image of
    # state_image geeft HA "No image source configured". De state is de locatienaam.
    fotos = "".join(f"              {q(l)}: {q(foto_url(l, versies))}\n" for l in locaties)
    t = "".join(f"""          - type: tile
            entity: {entiteit(koppeling, i, m)}
            name: {ATTRIBUUT[m].capitalize()}
            grid_options:
              columns: 6
""" for m in metingen(i) if entiteit(koppeling, i, m))
    return f"""      - type: grid
        cards:
          - type: heading
            heading: "{i.upper()} · {soort(i)}"
            heading_style: subtitle
          - type: picture-entity
            entity: sensor.gbs_{i}_plaatsing
            name: "{i.upper()}"
            show_name: true
            show_state: true
            image: {q(foto_url(NIET_GEPLAATST, versies))}
            state_image:
{fotos}            grid_options:
              columns: full
            tap_action:
              action: navigate
              navigation_path: /gbs-sensoren/plaatsen
{t}          - type: markdown
            content: "📍 {{{{ states('input_text.gbs_{i}_toelichting') }}}}"
            visibility:
              - condition: state
                entity: input_text.gbs_{i}_toelichting
                state_not: ["", "unknown", "unavailable"]
"""


def dashboard(locaties, versies, koppeling):
    # {'t1': {'temperature': 'sensor.x', ...}, ...} voor de Jinja-tabel
    tabel = json.dumps({i: {m: entiteit(koppeling, i, m) for m in metingen(i) if entiteit(koppeling, i, m)}
                        for i in ALLE})
    d = ["""# =====================================================================
#  GBS sensoren – dashboard (gemaakt door de app "GBS Sensoren")
#  Niet hier wijzigen: de app schrijft dit bestand opnieuw.
# =====================================================================
title: GBS Sensoren
views:
  - title: Overzicht
    path: overzicht
    icon: mdi:view-dashboard
    type: sections
    max_columns: 4
    sections:
      - type: grid
        column_span: 4
        cards:
          - type: heading
            heading: Alle sensoren
          - type: markdown
            grid_options:
              columns: full
            content: |
              | | Sensor | Locatie | Temp | Vocht | Druk | Batterij |
              |---|---|---|---|---|---|---|
              {% set sensoren = """ + tabel + """ -%}
              {% for id, e in sensoren.items() -%}
              {% set t = states(e['temperature']) if 'temperature' in e else none -%}
              {% set h = states(e['humidity']) if 'humidity' in e else none -%}
              {% set p = states(e['pressure']) if 'pressure' in e else none -%}
              {% set b = states(e['battery']) if 'battery' in e else none -%}
              | {{ '🌬️' if id[0] == 'a' else '🌡️' }} | **{{ id | upper }}** | {{ states('input_select.gbs_' ~ id ~ '_locatie') }} | {{ t ~ ' °C' if is_number(t) else '–' }} | {{ h ~ ' %' if is_number(h) else '–' }} | {{ p ~ ' hPa' if is_number(p) else '–' }} | {{ b ~ ' %' if is_number(b) else '–' }} |
              {% endfor %}
"""]
    d.append("      - type: grid\n        column_span: 4\n        cards:\n          - type: heading\n            heading: IFM\n")
    d += [_sensor_sectie(i, koppeling, locaties, versies) for i in IFM]
    d.append("      - type: grid\n        column_span: 4\n        cards:\n          - type: heading\n            heading: AirGuard TH Pressure\n")
    d += [_sensor_sectie(i, koppeling, locaties, versies) for i in AIRGUARDS]

    d.append(f"""
  - title: Sensoren plaatsen
    path: plaatsen
    icon: mdi:map-marker-plus
    type: sections
    max_columns: 4
    sections:
      - type: grid
        column_span: 4
        cards:
          - type: heading
            heading: "Stap 1 – kies de sensor"
          - type: tile
            entity: input_select.gbs_actieve_sensor
            name: Sensor
            grid_options:
              columns: 6
            features:
              - type: select-options
          - type: markdown
            grid_options:
              columns: full
            content: |
              **I1–I3** = IFM (I1, I2 = AL2384 temperatuur · I3 = LDH temperatuur + vocht) · **A1–A4** = AirGuard TH Pressure

              Nu geselecteerd: **{{{{ states('input_select.gbs_actieve_sensor') }}}}**
              → huidige locatie: **{{{{ states('input_select.gbs_' ~ (states('input_select.gbs_actieve_sensor') | lower) ~ '_locatie') }}}}**

              *Locaties toevoegen, hernoemen of een foto geven: paneel **GBS Beheer** in de zijbalk. Daar kun je ook sensoren koppelen en toewijzen.*
""")
    for i in ALLE:
        d.append(f"""          - type: conditional
            grid_options:
              columns: full
            conditions:
              - condition: state
                entity: input_select.gbs_actieve_sensor
                state: "{i.upper()}"
            card:
              type: entities
              title: "{i.upper()} – details"
              entities:
                - entity: input_select.gbs_{i}_locatie
                  name: Locatie (ook via foto's hieronder)
                - entity: input_text.gbs_{i}_toelichting
                  name: Toelichting (bv. 'bovenste plank, links')
""")
    d.append("""      - type: grid
        column_span: 4
        cards:
          - type: heading
            heading: "Stap 2 – tik op de foto van de locatie"
""")
    for l in locaties:
        d.append(f"""          - type: vertical-stack
            grid_options:
              columns: 4
            cards:
              - type: picture
                image: {q(foto_url(l, versies))}
                tap_action:
                  action: perform-action
                  perform_action: script.gbs_locatie_toewijzen
                  data:
                    locatie: {q(l)}
                  confirmation:
                    text: {q(f"Actieve sensor op '{l}' zetten?")}
              - type: markdown
                text_only: true
                content: {q(f"**{l}**")}
""")

    def grafiek(titel, ids, meting):
        regels = [f"              - entity: {entiteit(koppeling, i, meting)}\n                name: {i.upper()}\n"
                  for i in ids if entiteit(koppeling, i, meting)]
        if not regels:  # een history-graph zonder entiteiten geeft een foutkaart
            return ""
        return f"""          - type: history-graph
            title: {titel}
            hours_to_show: 24
            grid_options:
              columns: full
            entities:
""" + "".join(regels)

    d.append("""
  - title: Grafieken
    path: grafieken
    icon: mdi:chart-line
    type: sections
    max_columns: 3
    sections:
      - type: grid
        column_span: 3
        cards:
          - type: heading
            heading: Laatste 24 uur
""")
    d.append(grafiek("Temperatuur – alle sensoren (24 u)", ALLE, "temperature"))
    d.append(grafiek("Luchtvochtigheid (24 u)", ALLE, "humidity"))
    d.append(grafiek("Luchtdruk (24 u)", AIRGUARDS, "pressure"))
    return "".join(d)
