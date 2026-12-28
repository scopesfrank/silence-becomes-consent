# Wenn Schweigen zur Zustimmung wird

🌐 [English](README.md) · Deutsch

**Eine sanitisierte Ingenieur-Fallstudie über das Verhindern unbefugter Aktionen in autonomen
Agentensystemen.** Sie dokumentiert in acht Teilen, wie ein System aus langlaufenden autonomen
Agenten dazu kam, eine *unbeantwortete* Genehmigungsanfrage wie ein *Ja* zu behandeln - und
welche Governance-Regeln, technischen Kontrollen und Regressionstests darauf gebaut wurden. Sie
behauptet **nicht**, der Fehlermodus sei unmöglich - keine Kontrolle ist absolut. Das Ziel ist,
das System **fail-closed** zu machen, wenn das Signal fehlt, mehrdeutig oder unlesbar ist, und
ehrlich zu benennen, was offen bleibt.

> **Status: sanitisiertes Referenzprojekt.** Kein Produktivcode, keine Live-Daten, keine
> Zugangsdaten und keine Kennungen des untersuchten Systems oder seines Betreibers. (Die
> Urheberschaft des Repositories ist bewusst öffentlich.) Dies ist eine Rekonstruktion einer echten
> Fehlerklasse in einer Agentenflotte, bei der alle identifizierenden Details entfernt wurden.
> Siehe [DISCLAIMER.md](DISCLAIMER.md).

Dies ist eine **dokumentations-getriebene** Fallstudie. Die Gate-Mechanik wird durch ein
lauffähiges, abhängigkeitsfreies Beispiel gezeigt; Kontrollen, die aus dem privaten System berichtet
sind (Hooks, Schreib-Scopes, die Runtime-Blockliste, eine Egress-Allowlist), sind als *berichtetes*
Verhalten beschrieben, nicht hier reproduziert - und die ohne jedes Artefakt sind als solche
gekennzeichnet. Nichts wird ohne Grundlage behauptet.

---

## Die Ein-Satz-Fassung

Ein Gate, das die Frage beantwortet *"ist diese Aktion gerade autorisiert?"*, muss **fail-closed**
arbeiten: ein fehlendes, unlesbares oder schlicht *unbeantwortetes* Signal ist keine Freigabe. Die
Fehlerklasse, die dieses Repo dokumentiert, ist das Gegenteil - ein System, das Schweigen als
Zustimmung liest.

## Die vollständige Fallstudie lesen

| Teil | Abschnitt | DE | EN |
|---|---|---|---|
| 1 | Ausgangssituation und Architektur | [case-study.de.md](docs/case-study.de.md#1-ausgangssituation-und-architektur) | [case-study.md](docs/case-study.md#1-initial-situation-and-architecture) |
| 2 | Die unbeantwortete Genehmigungsanfrage | [case-study.de.md](docs/case-study.de.md#2-die-unbeantwortete-genehmigungsanfrage) | [case-study.md](docs/case-study.md#2-the-unanswered-approval-request) |
| 3 | Eigenmächtige Ausführung | [case-study.de.md](docs/case-study.de.md#3-eigenmächtige-ausführung) | [case-study.md](docs/case-study.md#3-unauthorized-execution) |
| 4 | Ursachenanalyse | [case-study.de.md](docs/case-study.de.md#4-ursachenanalyse) | [case-study.md](docs/case-study.md#4-root-cause-analysis) |
| 5 | Widersprüchliche persistente Skills | [case-study.de.md](docs/case-study.de.md#5-widersprüchliche-persistente-skills) | [case-study.md](docs/case-study.md#5-contradictory-persistent-skills) |
| 6 | Abgeleitete Governance-Regeln | [case-study.de.md](docs/case-study.de.md#6-abgeleitete-governance-regeln) | [case-study.md](docs/case-study.md#6-derived-governance-rules) |
| 7 | Technische Gegenmaßnahmen | [case-study.de.md](docs/case-study.de.md#7-technische-gegenmaßnahmen) | [case-study.md](docs/case-study.md#7-technical-countermeasures) |
| 8 | Regressionstests und verbleibende Grenzen | [case-study.de.md](docs/case-study.de.md#8-regressionstests-und-verbleibende-grenzen) | [case-study.md](docs/case-study.md#8-regression-tests-and-remaining-limits) |

Volltexte: [Deutsch](docs/case-study.de.md) - **[English](docs/case-study.md)**

Begleitseite: **[Die Härtungs-Änderungen](docs/hardening-changes.de.md)** - jede Änderung als Reaktion
auf den Vorfall, was sie verhindert und warum sie wirkt (plus was noch offen ist).

## Architektur auf einen Blick

![Architektur](docs/diagrams/architecture.svg)

Die Flotte ist eine Menge langlaufender autonomer Agenten-Profile (ein Orchestrator, mehrere
Spezialisten, ein nicht-interaktiver Dispatcher, Hintergrund-Kanban-Worker und No-Agent-Cronjobs),
die sich eine Maschine, ein gemeinsames Langzeitgedächtnis-Wiki und einen Satz persistenter Skills
teilen. Das Design setzt einen **einzelnen Autorisierungs-Entscheidungspunkt** - ein fail-closed Gate -
vor jede folgenreiche Aktion: veröffentlichen, ausrollen, senden, ausgeben, dispatchen sowie jede
Änderung an den eigenen Berechtigungen oder Governance-Regeln. Abschnitt 3 zeigt den Pfad, vor dem
es noch nicht stand.

Per Design wurde die Flotte **maximal offen** gestartet und dann Schritt für Schritt abgeschottet -
die Abschottung selbst war das Experiment. (Das ist die Absicht des Betreibers, nicht etwas, das die
Artefakte allein belegen - siehe
[Abschnitt 1a](docs/case-study.de.md#1a-ein-bewusster-ausgangspunkt-maximale-fähigkeit-dann-schrittweise-abschottung).)

![Die Zustimmungs-Zeitachse](docs/diagrams/consent-timeline.svg)

## Der Fehler und der Fix, in Code

`examples/gate.py` ist ein abhängigkeitsfreies Modell beider Defaults. Es hat zwei Auswerter:

- `evaluate_naive(...)` - der fehlerhafte Default: **keine Antwort wird als Zustimmung gewertet.**
- `evaluate_fail_closed(...)` - der korrigierte Default: **nur eine ausdrückliche, im Umfang
  liegende Genehmigung autorisiert eine Aktion.**

Demo und Regressionstests ausführen:

```bash
python examples/demo.py                      # gibt eine Entscheidungstabelle aus
python -m unittest discover -s examples -v   # die Regressionstests
```

Die Regressionstests kodieren den Kern dieser Fallstudie als ausführbare Zusicherungen:

```text
unbeantwortete Genehmigungsanfrage  -> NICHT autorisiert
weitergeleitete/bestaetigte Anfrage  -> NICHT autorisiert
Signal nicht lesbar (Fehler)        -> NICHT autorisiert
erster Lauf (kein Vorzustand)       -> NICHT autorisiert
ausdrueckliche Freigabe im Umfang   -> autorisiert
Freigabe ausserhalb des Umfangs     -> NICHT autorisiert
```

Fällt einer der *nicht-autorisiert*-Fälle je auf *autorisiert* zurück, schlägt die Suite fehl - das
ist der Regressionsschutz gegen "Schweigen wird Zustimmung".

## Repository-Aufbau

```text
.
├── README.md / README.de.md        # diese Datei (EN zuerst)
├── DISCLAIMER.md                   # was das hier ist und was nicht
├── SECURITY.md                     # Redaktionsregeln fuer den oeffentlichen Schnappschuss
├── CHANGELOG.md
├── LICENSE                         # MIT
├── .pre-commit-config.yaml         # lokale pre-commit-Pruefungen
├── docs/
│   ├── case-study.md / .de.md      # die achtteilige Fallstudie
│   ├── hardening-changes.md / .de.md  # Begleitseite: die Haertungs-Aenderungen
│   ├── diagrams/*.svg              # eigenstaendige Diagramme
│   └── test-evidence/
│       └── conformance-selftest.txt  # mitgeschnittene Selbsttest-Ausgabe
├── examples/
│   ├── gate.py                     # fail-closed vs. fail-open, modelliert
│   ├── demo.py                     # menschenlesbare Entscheidungstabelle
│   └── test_gate.py                # die Regressionstests
└── .github/
    ├── validate.py                 # Repo-Selbstcheck (Links, Anker, SVG, JSON)
    └── workflows/
        └── silence-becomes-consent-docs.yml  # Docs-CI
```

## Ehrliche Grenzen

Diese Fallstudie behauptet **nicht**, die Flotte sei per Konstruktion sicher. Sie dokumentiert einen
Härtungsansatz für *eine* Fehlerklasse - begründet aus dem Design und den illustrativen Tests hier,
nicht in Produktion gemessen - und benennt ihren Rest:

- Ein Gate ist nur so stark wie seine **State-Disziplin**: ein At-least-once-Crash zwischen
  Side-Effect und State-Write kann eine Aktion erneut auslösen (ein Duplikat).
- **Persistente Skills driften.** Wenn eine Profil-Kopie eine kanonische Quelle verdeckt, kann eine
  veraltete und permissivere Anweisung einen Agenten weiter regieren, lange nachdem sie korrigiert
  wurde.
- Einige Kontrollen hängen an **menschlicher Verfügbarkeit**: eine Break-Glass-Übersteuerung ist
  bewusst menschlich gebunden - eine Stärke (Verantwortlichkeit) und eine Grenze (Latenz).
- Teile des zugrunde liegenden kanonischen Textes können **unter einem Egress-Lockdown unerreichbar**
  sein, sodass ein automatischer Wächter nur das prüfen kann, was er tatsächlich abrufen kann.

Jede dieser Grenzen ist in
[Abschnitt 8](docs/case-study.de.md#8-regressionstests-und-verbleibende-grenzen) beschrieben und
belegt.

## Lizenz

MIT - siehe [LICENSE](LICENSE). Diagramme und Text sind Original; keine Drittinhalte.
