"""Terms of use / user-responsibility agreement and copyright guidance, in the app's languages (en, de, fr, es).

Like other music software, this app is a tool: it grants no rights in the music you enter, play or open. The user accepts the
terms once (installer licence page, or the first-run dialog for portable / Linux builds; the installer writes the same
`terms_accepted` value the app reads); the documentation (docs/COPYRIGHT_AND_USE.md, Help > Copyright and your responsibility) is the
guidance behind it. The language follows language.txt. General information, not legal advice. English prevails.
TERMS_OF_USE.txt is the English "agreement" text below, used as the installer's licence page.

CHANGELOG
2026-12-18  v2.1.1-13: per-export prompts removed; one agreement on first use (and in the installer) with "I agree" / "Decline and exit"; Help keeps the guidance.
2026-12-18  v2.1.1-12: every export of a copy showed the notice; text in en / de / fr / es.
2026-12-18  New (v2.1.1-11): short export notice, full notice window, jurisdiction-neutral wording.
"""
import os
from typing import Dict, Optional

from PySide6.QtCore import QSettings
from PySide6.QtWidgets import QApplication, QDialog, QHBoxLayout, QPushButton, QTextBrowser, QVBoxLayout, QWidget

TERMS_VERSION = "1"
ACCEPT_KEY = "terms_accepted"
_LANGUAGE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "language.txt")

TEXT: Dict[str, Dict[str, str]] = {
    "en": {
        "menu": 'Copyright and your responsibility',
        "terms_title": 'Terms of use and user responsibility',
        "agree": 'I agree',
        "decline": 'Decline and exit',
        "close": 'Close',
        "agreement": """TERMS OF USE AND USER RESPONSIBILITY (version 1)
KeyLab GrandOrgue Bridge and Stave Station, (c) 2026 Basil Mc Helm

By installing or using this software you agree to these terms. If you do not agree, do not install or use it.

1. Licence. The application code is licensed under the MIT Licence (see LICENSE) and is provided as is, without warranty of any kind. Third-party components keep their own licences (see THIRD_PARTY_NOTICES.md). Sample sets, organ definitions and other content you add have their own licences.

2. A tool only. The software converts MIDI and notation you supply into other forms (scores, PDF, MusicXML, tonic sol-fa sheets, MIDI files). It grants no rights in any music, does not check who owns it, and bundles no licence for any piece.

3. Your responsibility. You alone are responsible for holding the rights, licences or permissions needed under the law that applies to you for any music you enter, transcribe, print, copy, share, upload or perform, in any form the software produces. You will not use the software to infringe anyone's copyright or other rights.

4. Guidance, not advice. The documentation (docs/COPYRIGHT_AND_USE.md and Help > Copyright and your responsibility) explains in general terms what is usually permitted and what usually needs permission. It is general information, not legal advice, and laws differ between countries.

5. Liability. To the fullest extent the law allows, the author is not liable for any claim, loss or damage arising from your use of the software or from the music you put into it, and you agree to bear responsibility for your own use.

6. Changes. If these terms change, you will be asked to agree again.

Translations are provided for convenience; the English text prevails.""",
        "full": """# Copyright and your responsibility

*General information only, not legal advice. Copyright law differs between countries; if it matters, ask a qualified person or the rights holder.*

## What this app does
Stave Station and the Piano Roll turn MIDI you play, record or open into other forms: printed or PDF scores, MusicXML, tonic sol-fa sheets and MIDI files.
Like any DAW or notation program, it is a tool: it grants no rights in the music you put into it, and it cannot tell whether a piece is protected.
You are responsible for the music you transcribe, print, copy, share, upload or perform.

## Which copies count
In most countries the owner of a composition controls reproduction of it in **any** form, not only on paper. A score, a PDF, a MusicXML file, a tonic sol-fa sheet or a MIDI file
of a protected piece can each be a reproduction of that piece. Whether a private copy is allowed depends on your country's exceptions.

## Usually fine
- Your own compositions, arrangements of your own music and improvisations.
- Works in the public domain, **but check the edition**: a modern edition, arrangement, editorial markings, fingerings or a translated text can have its own copyright even when the composer's work does not.
- Music you hold a licence or written permission for, within the terms of that licence.
- Private study or research where your national law allows it (fair use, fair dealing or similar). These exceptions are narrow and differ widely; copying a score you could buy is often not covered.

## Normally needs permission or a licence
- Printing, photocopying, emailing, uploading or handing out copies of copyrighted music in any form above, including to a choir, congregation, class or festival.
- Making and sharing your own arrangement of a copyrighted piece.
- Copying lyrics or text that are still protected.

## Good to know
- Copyright arises automatically in most countries (members of the Berne Convention); no registration or (c) mark is needed.
- How long protection lasts depends on the country and the work. Examples: life of the author plus 50 years in South Africa, plus 70 years in the EU and the UK; the United States depends on the publication date. Check the rules where you live and where you publish.
- A church or venue licence (for example CCLI) or a collecting society licence (for example SAMRO, PRS, ASCAP) normally covers specific uses such as performance or showing lyrics, and often **not** copying or transcribing new scores or arrangements. Read the licence.
- Your own recorded performance carries rights of its own, separate from the copyright in the composition you played.

## Software licence
The application code is MIT licensed and provided as is, without warranty (see LICENSE). The author is not responsible for how the app is used or for any music you enter.
""",
    },
    "de": {
        "menu": 'Urheberrecht und Ihre Verantwortung',
        "terms_title": 'Nutzungsbedingungen und Verantwortung des Nutzers',
        "agree": 'Ich stimme zu',
        "decline": 'Ablehnen und beenden',
        "close": 'Schließen',
        "agreement": """NUTZUNGSBEDINGUNGEN UND VERANTWORTUNG DES NUTZERS (Version 1)
KeyLab GrandOrgue Bridge und Stave Station, (c) 2026 Basil Mc Helm

Mit der Installation oder Nutzung dieser Software stimmen Sie diesen Bedingungen zu. Wenn Sie nicht zustimmen, installieren oder nutzen Sie sie nicht.

1. Lizenz. Der Anwendungscode steht unter der MIT-Lizenz (siehe LICENSE) und wird ohne jede Gewähr bereitgestellt. Komponenten Dritter behalten ihre eigenen Lizenzen (siehe THIRD_PARTY_NOTICES.md). Klangsätze, Orgeldefinitionen und andere von Ihnen hinzugefügte Inhalte haben eigene Lizenzen.

2. Nur ein Werkzeug. Die Software wandelt MIDI und Notation, die Sie liefern, in andere Formen um (Noten, PDF, MusicXML, Tonic-Sol-fa-Blätter, MIDI-Dateien). Sie verleiht keine Rechte an Musik, prüft nicht, wem sie gehört, und enthält keine Lizenz für irgendein Stück.

3. Ihre Verantwortung. Sie allein sind dafür verantwortlich, die nach dem für Sie geltenden Recht nötigen Rechte, Lizenzen oder Erlaubnisse für jede Musik zu besitzen, die Sie eingeben, übertragen, drucken, kopieren, weitergeben, hochladen oder aufführen, in jeder Form, die die Software erzeugt. Sie nutzen die Software nicht, um Urheberrechte oder andere Rechte Dritter zu verletzen.

4. Orientierung, keine Beratung. Die Dokumentation (docs/COPYRIGHT_AND_USE.md und Hilfe > Urheberrecht und Ihre Verantwortung) erklärt allgemein, was üblicherweise erlaubt ist und was üblicherweise einer Erlaubnis bedarf. Sie ist allgemeine Information, keine Rechtsberatung, und die Gesetze unterscheiden sich von Land zu Land.

5. Haftung. Soweit gesetzlich zulässig, haftet der Autor nicht für Ansprüche, Verluste oder Schäden aus Ihrer Nutzung der Software oder aus der von Ihnen eingegebenen Musik; Sie tragen die Verantwortung für Ihre eigene Nutzung.

6. Änderungen. Ändern sich diese Bedingungen, werden Sie erneut um Zustimmung gebeten.

Übersetzungen dienen der Bequemlichkeit; maßgeblich ist der englische Text.""",
        "full": """# Urheberrecht und Ihre Verantwortung

*Nur allgemeine Information, keine Rechtsberatung. Das Urheberrecht unterscheidet sich von Land zu Land; im Zweifel fragen Sie eine fachkundige Person oder die Rechteinhaber.*

## Was diese App tut
Stave Station und die Piano Roll wandeln MIDI, das Sie spielen, aufnehmen oder öffnen, in andere Formen um: gedruckte Noten oder PDF, MusicXML, Tonic-Sol-fa-Blätter und MIDI-Dateien.
Wie jede DAW oder jedes Notensatzprogramm ist sie ein Werkzeug: Sie verleiht keine Rechte an der eingegebenen Musik und kann nicht erkennen, ob ein Stück geschützt ist.
Sie sind verantwortlich für die Musik, die Sie übertragen, drucken, kopieren, weitergeben, hochladen oder aufführen.

## Welche Kopien zählen
In den meisten Ländern kontrolliert der Rechteinhaber die Vervielfältigung seines Werks in **jeder** Form, nicht nur auf Papier. Eine Partitur, ein PDF, eine MusicXML-Datei, ein Tonic-Sol-fa-Blatt
oder eine MIDI-Datei eines geschützten Stücks kann jeweils eine Vervielfältigung dieses Stücks sein. Ob eine Privatkopie erlaubt ist, hängt von den Schranken des jeweiligen Landes ab.

## In der Regel unbedenklich
- Eigene Kompositionen, Bearbeitungen eigener Musik und Improvisationen.
- Gemeinfreie Werke, **aber die Ausgabe prüfen**: Eine moderne Ausgabe, Bearbeitung, redaktionelle Zusätze, Fingersätze oder ein übersetzter Text können eigenen Schutz haben, auch wenn das Werk des Komponisten frei ist.
- Musik, für die Sie eine Lizenz oder schriftliche Erlaubnis haben, im Rahmen dieser Lizenz.
- Privates Studium oder Forschung, soweit das nationale Recht es erlaubt (Fair Use, Fair Dealing, Schrankenbestimmungen). Diese Ausnahmen sind eng und sehr unterschiedlich; das Kopieren einer käuflichen Partitur ist oft nicht gedeckt.

## Braucht in der Regel Erlaubnis oder Lizenz
- Drucken, Fotokopieren, Mailen, Hochladen oder Verteilen von Kopien geschützter Musik in einer der genannten Formen, auch an Chor, Gemeinde, Kurs oder Festival.
- Eigene Bearbeitungen geschützter Stücke anfertigen und weitergeben.
- Noch geschützte Liedtexte oder Texte kopieren.

## Gut zu wissen
- Das Urheberrecht entsteht in den meisten Ländern automatisch (Mitglieder der Berner Übereinkunft); Registrierung oder (c)-Vermerk sind nicht nötig.
- Die Schutzdauer hängt vom Land und vom Werk ab. Beispiele: Lebenszeit des Urhebers plus 50 Jahre in Südafrika, plus 70 Jahre in der EU und im Vereinigten Königreich; in den USA hängt sie vom Veröffentlichungsdatum ab. Prüfen Sie die Regeln dort, wo Sie leben und veröffentlichen.
- Eine Kirchen- oder Veranstaltungslizenz (z. B. CCLI) oder eine Verwertungsgesellschaft (z. B. SAMRO, PRS, ASCAP, GEMA) deckt meist bestimmte Nutzungen wie Aufführung oder Anzeige von Liedtexten ab und oft **nicht** das Kopieren oder Übertragen neuer Noten oder Bearbeitungen. Lesen Sie die Lizenz.
- Ihre eigene aufgenommene Darbietung hat eigene Rechte, getrennt vom Urheberrecht an der gespielten Komposition.

## Softwarelizenz
Der Anwendungscode steht unter der MIT-Lizenz und wird ohne Gewähr bereitgestellt (siehe LICENSE). Der Autor ist nicht verantwortlich für die Nutzung der App oder für die eingegebene Musik.
""",
    },
    "fr": {
        "menu": "Droit d'auteur et votre responsabilité",
        "terms_title": "Conditions d'utilisation et responsabilité de l'utilisateur",
        "agree": "J'accepte",
        "decline": 'Refuser et quitter',
        "close": 'Fermer',
        "agreement": """CONDITIONS D'UTILISATION ET RESPONSABILITÉ DE L'UTILISATEUR (version 1)
KeyLab GrandOrgue Bridge et Stave Station, (c) 2026 Basil Mc Helm

En installant ou en utilisant ce logiciel, vous acceptez ces conditions. Si vous ne les acceptez pas, ne l'installez pas et ne l'utilisez pas.

1. Licence. Le code de l'application est sous licence MIT (voir LICENSE) et fourni tel quel, sans garantie d'aucune sorte. Les composants tiers conservent leurs propres licences (voir THIRD_PARTY_NOTICES.md). Les banques de sons, définitions d'orgues et autres contenus que vous ajoutez ont leurs propres licences.

2. Un simple outil. Le logiciel convertit le MIDI et la notation que vous fournissez en d'autres formes (partitions, PDF, MusicXML, feuilles de tonic sol-fa, fichiers MIDI). Il ne confère aucun droit sur la musique, ne vérifie pas à qui elle appartient et n'inclut aucune licence pour une œuvre.

3. Votre responsabilité. Vous êtes seul responsable de détenir les droits, licences ou autorisations requis par la loi qui vous est applicable pour toute musique que vous saisissez, transcrivez, imprimez, copiez, partagez, téléversez ou exécutez, sous toute forme produite par le logiciel. Vous n'utiliserez pas le logiciel pour porter atteinte aux droits d'auteur ou autres droits de quiconque.

4. Orientation, pas conseil. La documentation (docs/COPYRIGHT_AND_USE.md et Aide > Droit d'auteur et votre responsabilité) explique en termes généraux ce qui est en principe permis et ce qui demande en principe une autorisation. Il s'agit d'une information générale, pas d'un conseil juridique, et les lois diffèrent selon les pays.

5. Responsabilité. Dans toute la mesure permise par la loi, l'auteur n'est responsable d'aucune réclamation, perte ou dommage résultant de votre utilisation du logiciel ou de la musique que vous y saisissez ; vous assumez la responsabilité de votre propre usage.

6. Modifications. Si ces conditions changent, il vous sera demandé de les accepter à nouveau.

Les traductions sont fournies par commodité ; le texte anglais prévaut.""",
        "full": """# Droit d'auteur et votre responsabilité

*Information générale uniquement, pas un conseil juridique. Le droit d'auteur varie selon les pays ; en cas de doute, demandez à une personne qualifiée ou aux titulaires de droits.*

## Ce que fait cette application
Stave Station et le Piano Roll transforment le MIDI que vous jouez, enregistrez ou ouvrez en d'autres formes : partitions imprimées ou PDF, MusicXML, feuilles de tonic sol-fa et fichiers MIDI.
Comme tout séquenceur ou logiciel de notation, c'est un outil : il ne donne aucun droit sur la musique saisie et ne peut pas savoir si une œuvre est protégée.
Vous êtes responsable de la musique que vous transcrivez, imprimez, copiez, partagez, téléversez ou exécutez.

## Quelles copies comptent
Dans la plupart des pays, le titulaire des droits sur une composition contrôle sa reproduction sous **toute** forme, pas seulement sur papier. Une partition, un PDF, un fichier MusicXML, une feuille de tonic sol-fa
ou un fichier MIDI d'une œuvre protégée peut chacun constituer une reproduction de cette œuvre. L'autorisation d'une copie privée dépend des exceptions de votre pays.

## En général sans problème
- Vos propres compositions, arrangements de votre propre musique et improvisations.
- Les œuvres du domaine public, **mais vérifiez l'édition** : une édition moderne, un arrangement, des indications éditoriales, des doigtés ou un texte traduit peuvent avoir leur propre protection même si l'œuvre du compositeur n'en a plus.
- La musique pour laquelle vous avez une licence ou une autorisation écrite, dans les limites de cette licence.
- L'étude ou la recherche privée lorsque la loi nationale le permet (usage loyal, exceptions de copie privée ou d'étude). Ces exceptions sont étroites et très variables ; copier une partition que l'on pourrait acheter n'est souvent pas couvert.

## Demande en général une autorisation ou une licence
- Imprimer, photocopier, envoyer par courriel, téléverser ou distribuer des copies de musique protégée sous l'une des formes ci-dessus, y compris à une chorale, une paroisse, une classe ou un festival.
- Réaliser et partager votre propre arrangement d'une œuvre protégée.
- Copier des paroles ou des textes encore protégés.

## Bon à savoir
- Le droit d'auteur naît automatiquement dans la plupart des pays (membres de la Convention de Berne) ; aucun enregistrement ni symbole (c) n'est nécessaire.
- La durée de protection dépend du pays et de l'œuvre. Exemples : vie de l'auteur plus 50 ans en Afrique du Sud, plus 70 ans dans l'UE et au Royaume-Uni ; aux États-Unis, cela dépend de la date de publication. Vérifiez les règles là où vous vivez et publiez.
- Une licence d'église ou de lieu (par exemple CCLI) ou d'une société de gestion collective (par exemple SAMRO, PRS, ASCAP, SACEM) couvre en général des usages précis comme l'exécution ou l'affichage de paroles, et souvent **pas** la copie ou la transcription de nouvelles partitions ou d'arrangements. Lisez la licence.
- Votre propre interprétation enregistrée a ses propres droits, distincts du droit d'auteur sur la composition jouée.

## Licence du logiciel
Le code de l'application est sous licence MIT et fourni tel quel, sans garantie (voir LICENSE). L'auteur n'est pas responsable de l'usage de l'application ni de la musique saisie.
""",
    },
    "es": {
        "menu": 'Derechos de autor y su responsabilidad',
        "terms_title": 'Condiciones de uso y responsabilidad del usuario',
        "agree": 'Acepto',
        "decline": 'Rechazar y salir',
        "close": 'Cerrar',
        "agreement": """CONDICIONES DE USO Y RESPONSABILIDAD DEL USUARIO (versión 1)
KeyLab GrandOrgue Bridge y Stave Station, (c) 2026 Basil Mc Helm

Al instalar o usar este software acepta estas condiciones. Si no las acepta, no lo instale ni lo use.

1. Licencia. El código de la aplicación tiene licencia MIT (véase LICENSE) y se ofrece tal cual, sin garantía de ningún tipo. Los componentes de terceros conservan sus propias licencias (véase THIRD_PARTY_NOTICES.md). Los juegos de muestras, las definiciones de órganos y otros contenidos que usted añada tienen sus propias licencias.

2. Solo una herramienta. El software convierte el MIDI y la notación que usted aporta en otras formas (partituras, PDF, MusicXML, hojas de tonic sol-fa, archivos MIDI). No concede derechos sobre ninguna música, no comprueba de quién es y no incluye licencia para ninguna obra.

3. Su responsabilidad. Usted es el único responsable de contar con los derechos, licencias o permisos que exija la ley que le sea aplicable para cualquier música que introduzca, transcriba, imprima, copie, comparta, suba o interprete, en cualquier forma que produzca el software. No usará el software para infringir los derechos de autor ni otros derechos de nadie.

4. Orientación, no asesoramiento. La documentación (docs/COPYRIGHT_AND_USE.md y Ayuda > Derechos de autor y su responsabilidad) explica en términos generales lo que normalmente está permitido y lo que normalmente requiere permiso. Es información general, no asesoramiento jurídico, y las leyes difieren entre países.

5. Responsabilidad. En la mayor medida que permita la ley, el autor no responde de ninguna reclamación, pérdida o daño derivado de su uso del software o de la música que introduzca; usted asume la responsabilidad de su propio uso.

6. Cambios. Si estas condiciones cambian, se le pedirá que las acepte de nuevo.

Las traducciones se ofrecen por comodidad; prevalece el texto en inglés.""",
        "full": """# Derechos de autor y su responsabilidad

*Información general solamente, no asesoramiento jurídico. La ley de derechos de autor varía según el país; si es importante, consulte a una persona cualificada o a los titulares de los derechos.*

## Qué hace esta aplicación
Stave Station y el Piano Roll convierten el MIDI que usted toca, graba o abre en otras formas: partituras impresas o PDF, MusicXML, hojas de tonic sol-fa y archivos MIDI.
Como cualquier DAW o programa de notación, es una herramienta: no concede derechos sobre la música que se introduce y no puede saber si una obra está protegida.
Usted es responsable de la música que transcribe, imprime, copia, comparte, sube o interpreta.

## Qué copias cuentan
En la mayoría de los países, el titular de una composición controla su reproducción en **cualquier** forma, no solo en papel. Una partitura, un PDF, un archivo MusicXML, una hoja de tonic sol-fa
o un archivo MIDI de una obra protegida puede constituir, cada uno, una reproducción de esa obra. Que una copia privada esté permitida depende de las excepciones de su país.

## Normalmente sin problema
- Sus propias composiciones, arreglos de su propia música e improvisaciones.
- Obras de dominio público, **pero compruebe la edición**: una edición moderna, un arreglo, marcas editoriales, digitaciones o un texto traducido pueden tener protección propia aunque la obra del compositor ya no la tenga.
- Música para la que tenga licencia o permiso escrito, dentro de los términos de esa licencia.
- Estudio o investigación privados cuando la ley nacional lo permita (uso justo, límites o excepciones de copia privada). Estas excepciones son estrechas y muy variables; copiar una partitura que se podría comprar a menudo no está cubierto.

## Normalmente requiere permiso o licencia
- Imprimir, fotocopiar, enviar por correo, subir o repartir copias de música protegida en cualquiera de las formas anteriores, incluso a un coro, una parroquia, una clase o un festival.
- Hacer y compartir su propio arreglo de una obra protegida.
- Copiar letras o textos que aún estén protegidos.

## Conviene saber
- El derecho de autor nace automáticamente en la mayoría de los países (miembros del Convenio de Berna); no hace falta registro ni símbolo (c).
- La duración de la protección depende del país y de la obra. Ejemplos: vida del autor más 50 años en Sudáfrica, más 70 años en la UE y el Reino Unido; en Estados Unidos depende de la fecha de publicación. Compruebe las normas donde vive y donde publica.
- Una licencia de iglesia o local (por ejemplo CCLI) o de una entidad de gestión colectiva (por ejemplo SAMRO, PRS, ASCAP, SGAE) normalmente cubre usos concretos como la interpretación o la proyección de letras, y a menudo **no** la copia o transcripción de partituras o arreglos nuevos. Lea la licencia.
- Su propia interpretación grabada tiene derechos propios, distintos del derecho de autor sobre la composición que tocó.

## Licencia del software
El código de la aplicación tiene licencia MIT y se ofrece tal cual, sin garantía (véase LICENSE). El autor no es responsable del uso de la aplicación ni de la música introducida.
""",
    },
}


def language() -> str:
    """The app's language code from language.txt; English when missing or unknown."""
    try:
        with open(_LANGUAGE_FILE, encoding="utf-8") as handle:
            code = handle.read().strip().lower()
    except OSError:
        return "en"
    return code if code in TEXT else "en"


def text(key: str) -> str:
    return TEXT[language()].get(key) or TEXT["en"][key]


def default_settings() -> QSettings:
    """The Stave Station's own settings store; the Windows installer writes `terms_accepted` into the same place."""
    return QSettings("KeyLabGrandOrgue", "MidiStave")


def accepted(settings: Optional[QSettings] = None) -> bool:
    """True once the current terms version has been accepted (installer or first-run dialog)."""
    store = settings if settings is not None else default_settings()
    return str(store.value(ACCEPT_KEY, "")) == TERMS_VERSION


def _dialog(parent: Optional[QWidget], title: str, body: str, markdown: bool, buttons: Dict[str, bool]) -> bool:
    """A scrolling text window with one or two buttons; True when the first (accepting) button is pressed."""
    dialog = QDialog(parent)
    dialog.setWindowTitle(title)
    dialog.resize(680, 580)
    box = QVBoxLayout(dialog)
    view = QTextBrowser()
    if markdown:
        view.setMarkdown(body)
    else:
        view.setPlainText(body)
    box.addWidget(view, 1)
    row = QHBoxLayout()
    row.addStretch(1)
    for label, accepting in buttons.items():
        button = QPushButton(label)
        button.clicked.connect(dialog.accept if accepting else dialog.reject)
        row.addWidget(button)
    box.addLayout(row)
    return dialog.exec() == QDialog.DialogCode.Accepted


def show_full(parent: Optional[QWidget] = None) -> None:
    """Help > Copyright and your responsibility: the guidance text."""
    _dialog(parent, text("menu"), text("full"), True, {text("close"): True})


def show_terms(parent: Optional[QWidget] = None) -> None:
    """Help > Terms of use: the agreement text, read only."""
    _dialog(parent, text("terms_title"), text("agreement"), False, {text("close"): True})


def require_agreement(settings: Optional[QSettings] = None) -> bool:
    """First-run gate: True when the terms are (now) accepted, False when declined. Asks only when not yet accepted."""
    store = settings if settings is not None else default_settings()
    if accepted(store):
        return True
    if QApplication.instance() is None:
        QApplication([])
    if _dialog(None, text("terms_title"), text("agreement"), False, {text("agree"): True, text("decline"): False}):
        store.setValue(ACCEPT_KEY, TERMS_VERSION)
        store.sync()
        return True
    return False
