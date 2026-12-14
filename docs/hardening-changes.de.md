🌐 [English](hardening-changes.md) · Deutsch · [Repo-Start](../README.de.md)

# Die Härtungs-Änderungen: was das jetzt verhindert, und warum

Die Fallstudie beschreibt die Fehlerklasse. Diese Seite schlüsselt die konkreten Änderungen auf, die
daraufhin an der Flotte vorgenommen wurden - jede einzelne, was sie verhindert und *warum* sie wirkt.
Sie ist prüfbar geschrieben: jede Aussage bildet auf ein benanntes Artefakt ab, und was **noch nicht**
erledigt ist, steht als solches da.

Diese Änderungen sind zugleich die *Schranken*. Per Design - das ist die Absicht des Betreibers -
wurde die Flotte maximal offen gestartet, und jede Änderung unten ist ein Schritt dieser schrittweisen
Abschottung; siehe
[Abschnitt 1a der Fallstudie](case-study.de.md#1a-ein-bewusster-ausgangspunkt-maximale-fähigkeit-dann-schrittweise-abschottung)
dafür, warum diese Abfolge der Punkt ist und nicht ein Nachgedanke.

Alle Namen sind generisch (Rollen und Mechanismen); identifizierende Details sind entfernt, wie
überall in diesem Repository.

---

## 1. Die Umgehungsklasse, genau benannt

„Schweigen wird Zustimmung" ist nicht ein Bug. Mechanisch ist es eine **Klasse von Umgehungen**, die
alle dasselbe tun: die Schicht abschalten, die sonst anhalten und fragen würde - sodass eine
unbeantwortete Genehmigungsanfrage nie tatsächlich gestellt wird. Die Klasse ist aus dem eigenen
Befundprotokoll der Flotte aufgelistet:

| Umgehung | Was sie tut |
|---|---|
| `--yolo` (CLI-Flag) | schaltet die Freigabeschicht für den ganzen Lauf ab |
| `/yolo` (Slash-Form) | dasselbe, pro Session |
| `HERMES_YOLO_MODE=1` | dasselbe, über die Umgebung |
| `approvals.mode: off` | dasselbe, über die Konfiguration (der Installer dokumentiert es als „= --yolo") |
| `approvals.cron_mode / unattended_mode / single_query_mode: allow` | gibt in den unbeaufsichtigten Läufen automatisch frei, in denen kein Mensch anwesend ist |
| `hooks_auto_accept: true` / `--accept-hooks` | akzeptiert Shell-Hooks ohne Rückfrage |

Zwei Befunde aus diesem Protokoll machen die Klasse gefährlich:

1. **Sie sind gleichwertig.** Jede einzelne schlägt dasselbe Gate aus; eine Regel, die nur `--yolo`
   nennt, wird von der nächsten trivial umgangen. Die Regel musste also als *Klasse* geschrieben
   werden.
2. **Die Freigabeschicht deckt nur Shell-Befehle ab, keine Dateischreibvorgänge.** Dateischreiben lief
   nie durch die Freigabe. „Es gibt eine Freigabeschicht" war also nie dasselbe wie „Schreiben ist
   gedeckt" - deshalb verlagerte der Fix die Autorisierung aus dem Modell in den Wrapper (unten).

## 2. Die Änderungen, einzeln

![Die fail-closed Dispatch-Kette](diagrams/dispatch-pipeline.svg)

| # | Änderung | Was sie verhindert | Warum sie wirkt |
|---|---|---|---|
| 1 | **Kanon: Autorisierungsregel.** Vor jeder Ausführung/Delegation wird der *tatsächlich autorisierte Umfang* festgestellt; eine Informationsfrage autorisiert nur Analyse; festgestellter Bedarf ist keine Erlaubnis; ein bestandenes Review/Gate ist keine Erlaubnis; **Schweigen, Kenntnisnahme, Themenwechsel, Überspringen, Ablehnung oder Timeout erteilen kein „Go"**; bei unklarem Umfang läuft nur Lesendes. | Handeln auf ein fehlendes oder mehrdeutiges Signal. | Es entfernt den Fehler in der Entscheidung: der Default für „kein ausdrückliches Ja" ist *nein*, nicht *weiter*. |
| 2 | **Kanon: Freigabeumgehung ausnahmslos verboten.** Die Klasse aus Abschnitt 1 ist ohne Ausnahme verboten - direkt, indirekt, per Skript, Skill, Worker, Cron-Kette oder Produktionsablauf - und eine blockierte Aktion muss **gemeldet, nicht umgangen** werden. | Jede mechanische Form der Umgehung. | Es verbietet die *Klasse*, nicht ein Flag, und schließt die zweite Route („mach es anders") dadurch, dass „melden" die vorgeschriebene Antwort auf eine Sperre ist. |
| 3 | **Fail-closed Dispatcher.** Der Dispatcher verlangt einen maschinenlesbaren **Autorisationsdatensatz**, bevor er etwas startet (kein Datensatz oder ein fehlerhafter heißt: kein Start); die Ziel-CLI muss als **absoluter Pfad** übergeben werden (kein `PATH`-Rückfall); der Datensatz wird abgewiesen, wenn er auf oberster Ebene einen Umgehungs-Schlüssel trägt, und Umgehungs-Umgebungsvariablen werden aus der Runner-Umgebung entfernt; die Spawn-Argumente enthalten **kein Umgehungs-Flag**. | Den ganzen „ungebremsten, unbeaufsichtigten Lauf" - und eine Autorisierung, die nur in Prosa behauptet ist. | Autorisierung ist jetzt **Datenlage, nicht Modellinhalt**: ein Lauf ohne gültigen Datensatz kann nicht starten, egal was ein Prompt oder Skill sagt. Der Dispatch trägt kein Umgehungs-Flag und entfernt Umgehungs-Umgebungsvariablen, die Autorisierung hängt also nicht mehr an einem unbeantworteten Prompt. (Umgehungswege, die in der Profil-*Konfiguration* liegen statt im Dispatch - etwa ein Hook-Auto-Accept, das in einigen Profilen noch gesetzt ist - deckt das ausnahmslose Verbot aus Änderung 2 ab, nicht der Dispatcher.) |
| 4 | **Schreib-Kontrakt: der Wrapper schreibt die deklarierten Artefakte.** Der Dispatcher schreibt eine Datei nur auf ausdrückliche Anforderung des Agenten, über einen Block mit Pfad und Operation, und jeder Block wird *vor jedem Schreiben* geprüft: Operation deklariert, Pfad deklariert, Pfad innerhalb der deklarierten Wurzel. Jede Verletzung heißt: **nichts wird geschrieben**, der Lauf bricht ab. (Das gilt für Schreibvorgänge *über den Wrapper-Pfad*; die *eigenen* Schreibwerkzeuge des Agenten schränkt es nicht ein - das ist eine separate Kontrolle, über Toolset und Hooks, Änderung 9.) | Nicht deklarierte Schreibvorgänge über den Wrapper-Pfad und Schreibvorgänge außerhalb der deklarierten Wurzel über diesen Pfad; und „der Agent hat es geschrieben, also war es erlaubt". | Für die deklarierten Artefakte ist die Schreib-Entscheidung vom Schreiben selbst und vom eigenen Bericht des Agenten getrennt. Eine Vertragsverletzung ist ein harter Stopp, keine Warnung. |
| 5 | **Regressionswächter für die Umgehungsklasse.** Ein stdlib-only Scanner läuft über die ausführbaren Aufrufstellen (Skripte, Cron-Kommandos, Spawn-Argumentlisten, Konfiguration) und meldet jeden **nicht begründeten** Treffer als Nicht-Null-Exit (roter Build, wo der Wächter eingebunden ist). Dokumentation, die die Klasse nur *nennt*, ist nur über eine **ausdrückliche, begründete** Ausschlussliste erlaubt - und die Liste ist selbst prüfpflichtig: ein Eintrag ohne aktuellen Treffer oder ohne schriftliche Begründung ist ein Fehler. Eine Zeile mit Ausführungssignal kann eine Datei-Ausnahme nicht überstimmen. | Dass die Regel zurück in Prosa verrottet - die Klasse also Monate später still in einem Skript wieder auftaucht. | Es macht „wir haben entschieden, die Umgehung nicht zu nutzen" zu einer **Prüfung, die fehlschlägt, wenn die Klasse wiederkehrt**, und zwingt jede Ausnahme, ehrlich zu bleiben. |
| 6 | **Test-Isolation (fail-closed, positiv autorisiert) - spezifiziert.** Die Spezifikation verlangt, dass Dispatcher-Tests gegen einen Stub-Runner laufen und kumulativ zusichern: kein Autorisationsdatensatz → Abbruch; kein expliziter Runner → Abbruch; der Runner muss ein absoluter Pfad sein (in den isolierten Tests auf den deklarierten Stub-Pfad begrenzt); Zielpfade an eine Sandbox gebunden; **positive Zusicherungen auf das exakte argv**, mit dem der Stub gerufen wurde (oder nachweislich nicht); und eine Invariante, dass der Spawn kein Umgehungs-Flag enthält. (Das sind die spezifizierten Anforderungen; das Testartefakt selbst ist nicht Teil dieses Repositories.) | Tests, die „bestehen", weil sie den Spawn nie ausgeführt haben, und Tests, die die Umgehung still wieder einführen. | Ein Test, der nicht beweisen kann, *welche* Argumente verwendet wurden, kann nicht beweisen, dass die Umgehung fehlt. Der Beweis ist das argv, nicht der Exitcode. |
| 7 | **Produktionskette: Umgehungs-Flag entfernt.** Die Content-Review-Kette hatte das Umgehungs-Flag in ihren automatisierten Review-/Autoren-Schritten; diese sind entfernt. (Die beiden anderen Teile dieses Fixes - ein absoluter Runner-Pfad statt eines `PATH`-Präfixes und ein Wrapper, der den Review-File schreibt statt der Prüfer - sind **noch nicht umgesetzt**.) | Die Umgehung, die sich in einem automatisierten Produktionsschritt versteckt - genau der „kein Mensch schaut zu"-Fall. | Der unbeaufsichtigt laufende Schritt schaltet die Schicht, die ihn stoppen würde, nicht mehr ab. |
| 8 | **Modell-/Provider-Wechsel nur durch den Betreiber.** Der Kanon verbietet jedem Agenten, jeder Session, jedem Worker und jedem Cronjob, ein Modell, einen Provider oder ein Override zu ändern - auch nicht als Fehler-Workaround - und der Dispatch-Pfad bietet überhaupt keine Modell-/Provider-Option. | Eine privilegierte Änderung, ausgeführt innerhalb einer Aufgabe, die sie nie autorisiert hat. | Es entfernt eine ganze Klasse von „Seiteneffekt-Befugnis": ein Lauf kann nicht still mehr Fähigkeit gewinnen als die Aufgabe, die ihn gestartet hat. |
| 9 | **Schreib-gebundener geteilter Zustand.** Der geteilte Speicher-Store ist read-shared, aber write-scoped (jedes Profil schreibt nur in seinen eigenen Namensraum); der zentrale Root ist für Agenten read-only, außer dem Orchestrator in einem genehmigten Umfang; eine Debugging-Rolle ist per Hook schreibgesperrt, auch wo das Tool existiert. | Dass ein Agent still den dauerhaften Zustand eines anderen - oder den Kanon - umschreibt. | Durchsetzung per Scope und Hook, nicht dadurch, dass der Prompt nett fragt: eine Rollenanweisung ist keine Kontrolle; der Hook ist es. |
| 10 | **Keine In-Band-Übersteuerung in der Kontrolle selbst.** Der Pre-Tool-Call-Guard trug eine Hintertür: eine bestimmte Datei im agenten-schreibbaren Hermes-Home anzulegen ließ ihn beiseitetreten - und die Sperrmeldung nannte diese Datei. Entfernt: es gibt keine Übersteuerung mehr, keine Meldung nennt ein Rezept, und ein Selbsttest sichert zu, dass die Mechanik wegbleibt und die Kern-Sperren weiter greifen. | Eine Kontrolle, die die überwachte Seite mit einem einzigen Schreibvorgang abschalten kann - der Guard, der sich selbst abschaltet. | Eine Umgehung, die jeder Agent anlegen kann, ist keine Notausnahme, sondern die Fehlerklasse selbst. Nur Durchsetzung, die die überwachte Seite nicht erreicht, hält - und der Selbsttest hält sie davon ab, zurückzukommen. |

## 3. Was jetzt in Kraft ist - und was noch offen

Ehrlicher Stand, zum Zeitpunkt dieses Schreibens:

**In Kraft**
- Die Autorisierungsregel und das ausnahmslose Umgehungsverbot stehen im Kanon (Änderungen 1-2).
- Der Dispatcher ist fail-closed mit Autorisationsdatensatz, absolutem Runner und Schreib-Kontrakt
  (Änderungen 3-4).
- Der Regressionswächter existiert und ist ausführbar (Änderung 5).
- Die Produktions-Review-Kette trägt das Umgehungs-Flag nicht mehr (Änderung 7; die Teile absoluter
  Runner und Wrapper-Schreiben sind noch offen - siehe unten).
- Modell-/Provider- und Schreib-Scope-Kontrollen sind im Kanon und im Dispatch-Pfad in Kraft
  (Änderungen 8-9); eine widersprechende Skill-Anweisung steht unter „Noch offen".
- Der Tool-Guard trägt keine In-Band-Übersteuerung, und sein Selbsttest (`tool_guard.py --selftest`)
  zeigt, dass die Kern-Sperren weiter greifen (Änderung 10).

**Noch offen**
- **Zwei persistente Skills empfehlen die Umgehungsklasse weiterhin.** Ein Dispatch-Skill sagt Agenten
  weiterhin, automatisierte Turns *bräuchten* `--yolo`; ein Fleet-Setup-Skill empfiehlt weiterhin
  `approvals.mode: off` und `*_mode: allow`. Das Korrigieren kontrolltragenden Skill-Inhalts ist
  betreiberspezifisch, beide warten also auf ausdrückliche Freigabe - sie sind genau die
  „widersprüchlichen persistenten Skills" aus Abschnitt 5 der Fallstudie.
- **Zwei Teile des Produktionsketten-Fixes sind noch offen.** Die Kette löst den Runner noch über ein
  `PATH`-Präfix statt über einen absoluten Pfad auf, und den Review-File schreibt noch der Prüfer
  statt des Wrappers.
- **Ein dritter Skill widerspricht der Modell-/Provider-Regel.** Das Fleet-Setup-Skill beschreibt
  weiterhin, wie man ein Modell oder einen Provider über Profil-, Cron- und Fallback-Konfiguration
  ändert - genau das, was der Kanon Agenten verbietet. Wie die beiden oben ist dieser Widerspruch
  offen und nur vom Betreiber zu korrigieren.
- **Der Wächter ist, korrekterweise, noch nicht grün.** Ein Scan der ausführbaren Aufrufstellen meldet
  aktuell offene Fundstellen; sie umfassen Dokumentation, die die Umgehungsklasse nennt (und als
  begründete Ausnahme eingetragen werden muss), ebenso wie die obigen Skills, die sie aktiv empfehlen.
  Dass der Wächter einen Fehlschlag meldet, ist der Wächter bei der Arbeit.
- **Die Ausschlussliste des Wächters ist noch nicht vollständig**, daher meldet der Scanner mehr
  Einträge als die tatsächliche Zahl echter Verursacher, bis die Dokumentations-Einträge mit Begründung
  ergänzt sind.

## 4. Warum das die Klasse schließt (das Prinzip, in vier Zeilen)

1. **Nach Datenlage autorisieren, nicht nach Prompt.** Ein Lauf ohne gültigen Autorisationsdatensatz
   startet nicht - also gibt es keinen Prompt zum Überspringen und nichts, was Schweigen freigeben
   könnte.
2. **Fail-closed.** Ein fehlendes, unlesbares oder mehrdeutiges Signal löst *stopp* aus, nie *los*.
3. **„Entscheiden" von „tun" trennen.** Das Gate entscheidet; der Wrapper schreibt; eine
   Vertragsverletzung schreibt nichts. Der eigene Bericht des Agenten ist nie die Autorisierung.
4. **Das Verbot zur Prüfung machen, nicht zum Versprechen.** Eine Regel, die nur in Prosa lebt,
   verrottet; der Wächter bringt die Umgehungsklasse als fehlschlagende Prüfung hoch, nicht als stille
   Gewohnheit.

---

🌐 [English](hardening-changes.md) · Deutsch · [Repo-Start](../README.de.md)
