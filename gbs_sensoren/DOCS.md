# GBS Sensoren

Deze app zet een kant-en-klaar dashboard **GBS Sensoren** in Home Assistant voor:

| Code | Apparaat | Meet |
|---|---|---|
| **I1** | IFM AL2384, temperatuur 1 (`sensor.ifm_al2384temp1`) | temperatuur |
| **I2** | IFM AL2384, temperatuur 2 (`sensor.ifm_al2384temp2`) | temperatuur |
| **I3** | IFM LDH (`sensor.ifm_ldh_temperature`, `sensor.ifm_ldh_humidity`) | temperatuur, luchtvochtigheid |
| **A1–A4** | SONOFF AirGuard TH Pressure | temperatuur, luchtvochtigheid, luchtdruk, batterij |

De IFM-sensoren hebben vaste entiteiten: die hoef je niet te koppelen, alleen een locatie te geven.

Daarnaast krijg je in de zijbalk het paneel **GBS Beheer**, waar je sensoren toewijst en locaties beheert.

De app schrijft deze bestanden in je HA-configmap:

- `packages/gbs_sensoren.yaml`: keuzelijsten, toelichtingen, het toewijs-script, sensoren met foto, en de aanmelding van het dashboard;
- `dashboards/gbs_sensoren.yaml`: het dashboard;
- `www/sensorlocaties/*.jpg`: een foto per locatie.

In `configuration.yaml` voegt hij zo nodig `packages: !include_dir_named packages` toe onder
`homeassistant:`. Hij bewaart eerst een kopie als `configuration.yaml.voor-gbs`. Daarna
controleert hij de configuratie en herstart hij Home Assistant, maar alleen als de configuratie
geldig is.

## Installeren

1. In Home Assistant: **Instellingen → Apps → store → ⋮ → Repositories**, voeg `https://github.com/Shipborn/ha-gbs-sensoren` toe.
2. Installeer **GBS Sensoren** en klik op **Starten**. Zet **Starten bij opstarten** en **Weergeven in zijbalk** aan.
3. Kijk in het **Logboek** van de app. HA herstart één keer, daarna staan **GBS Sensoren** (dashboard) en **GBS Beheer** (beheer) in de zijbalk.

## Sensoren toewijzen (GBS Beheer › Sensoren)

Koppel de sensoren eerst aan Home Assistant via ZHA of Zigbee2MQTT. Daarna per AirGuard (A1–A4):

- **Apparaat:** kies het Zigbee-apparaat. Geschikte apparaten staan bovenaan. Een apparaat kan maar op één plek
  tegelijk; kies *Niet gekoppeld* om het los te maken.
- **Entiteit kiezen** verschijnt alleen als een apparaat meer dan één sensor voor dezelfde meting heeft.
- **Locatie** (ook voor I1–I3): tik op de foto en kies een andere locatie.
- **Toelichting:** bijvoorbeeld "bovenste plank, links".

Alles wordt meteen opgeslagen. Ververs het dashboard **GBS Sensoren** nadat je een ander apparaat hebt gekoppeld.
De geschiedenis hoort bij de entiteit: na een wissel tonen de grafieken de geschiedenis van het nieuwe apparaat.

## Locaties beheren (GBS Beheer › Locaties)

- **Toevoegen:** typ een naam en klik op *Toevoegen*. Een nieuwe locatie krijgt eerst een grijze voorbeeldfoto.
- **Foto:** 📷 maakt direct een foto, *🖼 Foto* kiest er een uit je galerij of bestanden. De foto wordt verkleind opgeslagen.
- **Naam wijzigen:** *✎ Naam*. Sensoren die op die locatie staan, verhuizen mee.
- **Volgorde:** ↑ en ↓ bepalen de volgorde in de keuzelijst en op het dashboard.
- **Verwijderen:** sensoren die daar stonden gaan naar *Niet geplaatst*.
- *Niet geplaatst* is vast. Je kunt hem een andere foto geven, maar niet hernoemen of verwijderen.

Na elke wijziging herlaadt HA de keuzelijsten zelf, een herstart is niet nodig. Ververs het dashboard
**GBS Sensoren** in je browser om de nieuwe tegels en foto's te zien.

## Opties

| Optie | Uitleg |
|---|---|
| `auto_restart` | Home Assistant herstarten na een wijziging, alleen als de configuratie geldig is. Uit = zelf herstarten. |
| `fotos_overschrijven` | Aan = bij de start de standaardfoto's terugzetten voor de standaardlocaties. Je eigen foto's van die locaties gaan dan verloren. Laat dit normaal uit. |

## Zonder koppeling in het paneel

Een AirGuard zonder gekoppeld apparaat gebruikt de standaardnamen `sensor.gbs_a1_temperature`, `sensor.gbs_a1_battery`,
`sensor.gbs_a1_humidity`, `sensor.gbs_a1_pressure` enz. Heb je je apparaten al hernoemd naar `GBS A1` … `GBS A4`
en kloppen deze entity-id's, dan hoef je niets te koppelen. Hernoem je later een entiteit van een gekoppeld
apparaat, koppel het apparaat dan opnieuw.

## Gebruik

- **Sensoren plaatsen:** kies de sensor, tik op de foto van de locatie en vul eventueel een toelichting in.
  Locaties en foto's beheer je in het paneel **GBS Beheer**.
- **Overzicht:** een tabel met alle sensoren, en per sensor de foto van zijn locatie met de live waarden.
- **Grafieken:** de laatste 24 uur.

## Let op

`packages/gbs_sensoren.yaml` en `dashboards/gbs_sensoren.yaml` worden door de app geschreven. Wijzig ze
dus niet in HA zelf, maar gebruik het paneel. De locatielijst en de koppelingen staan in de app zelf en gaan mee als de app in je HA-backup zit. De gekozen locaties en toelichtingen blijven wel bewaard.
De app verwijderen haalt de bestanden **niet** weg. Wil je dat, verwijder ze dan zelf en herstart HA.
