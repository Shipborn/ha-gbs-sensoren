# Status

**1.3.0 (2026-12-03)**: T1–T4 (IP65-sondes) en A5 weg. Nieuw: groep **IFM** met I1 (`sensor.ifm_al2384temp1`), I2 (`sensor.ifm_al2384temp2`) en I3 (`sensor.ifm_ldh_temperature` + `sensor.ifm_ldh_humidity`); vaste entiteiten, wel een eigen locatie en toelichting. Lokaal getest tegen `tools/nep_ha.py`. Op de echte HA blijven de oude template-sensoren `sensor.gbs_t1..t4/a5_plaatsing` als verweesde entiteiten achter; die kun je in HA verwijderen.

**1.2.1 (2026-11-30)**: "Configuration error" op de fotokaarten opgelost (geen afbeeldingsbron), foto over de volle breedte, geen "unknown" meer bij een lege toelichting. Dashboardkaarten worden nu in CI gecontroleerd. 1.2.0 draait op een echte HA: koppelen en de waarden in de tabel werken. Nog te bekijken op de HA: de fotokaarten van 1.2.1. (A5 is in 1.3.0 vervallen.)

**1.2.0 (2026-11-30)**: paneel heet nu **GBS Beheer**, met een nieuw tabblad **Sensoren**: apparaat koppelen, locatie kiezen op foto, toelichting en live waarden. Opgelost: een keuzelijst die tijdelijk `unavailable` was, zette de sensor op Niet geplaatst. Lokaal getest (API en browser) tegen `tools/nep_ha.py`.

**1.1.0 (2026-11-27)**: paneel **GBS Locaties** (ingress). Daarin voeg je locaties toe, hernoem je ze, verwijder je ze, zet je ze op volgorde en upload je foto's (camera of galerij). Na een wijziging herlaadt de app HA, zonder herstart. Lokaal getest tegen `tools/nep_ha.py`.

**1.0.0**: eerste app-versie (installer en dashboard).

Nog te doen:
- Op een echte HA controleren of de IFM-entity-id's kloppen en waarden geven.
- Op een echte HA testen: de build, de ingress, het herladen, en foto-upload vanuit de HA-app op telefoon.
- Controleren of de AirGuard TH Pressure met luchtdruk in de apparatenlijst staat.
- De apparatenlijst (template-API) op een echte HA testen.
