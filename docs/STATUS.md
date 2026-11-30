# Status

**1.2.0 (2026-11-30)**: paneel heet nu **GBS Beheer**, met een nieuw tabblad **Sensoren**: apparaat koppelen, locatie kiezen op foto, toelichting en live waarden. Opgelost: een keuzelijst die tijdelijk `unavailable` was, zette de sensor op Niet geplaatst. Lokaal getest (API en browser) tegen `tools/nep_ha.py`.

**1.1.0 (2026-11-27)**: paneel **GBS Locaties** (ingress). Daarin voeg je locaties toe, hernoem je ze, verwijder je ze, zet je ze op volgorde en upload je foto's (camera of galerij). Na een wijziging herlaadt de app HA, zonder herstart. Lokaal getest tegen `tools/nep_ha.py`.

**1.0.0**: eerste app-versie (installer en dashboard).

Nog te doen:
- Op een echte HA testen: de build, de ingress, het herladen, en foto-upload vanuit de HA-app op telefoon.
- Controleren of de AirGuard TH Pressure met luchtdruk in de apparatenlijst staat.
- De apparatenlijst (template-API) op een echte HA testen.
