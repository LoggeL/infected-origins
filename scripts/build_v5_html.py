#!/usr/bin/env python3
"""Baut index.html (Geschichte in Bildern) und screenplay/infected-origins-v5.html aus dem Drehbuch v5.

Aufruf: python3 scripts/build_v5_html.py
Texte des Drehbuchs, Tabellen und Requisiten kommen aus screenplay/infected-origins-v5.md,
Bildbeschreibungen und Kamera-Notizen aus assets/v5/bilder.json.
"""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MD = ROOT / "screenplay" / "infected-origins-v5.md"
BILDER = json.loads((ROOT / "assets" / "v5" / "bilder.json").read_text(encoding="utf-8"))
E = html.escape
TITELBILD = "titel"

# Kennung, Nummer, Name, Überschrift im Drehbuch, ein Satz dazu
AKTE = [
    ("prolog", "", "Prolog", "PROLOG", "Richard probiert das Mittel zuerst an sich selbst aus."),
    ("liebe", "I", "Liebe", "I — LIEBE", "Eine Familie hält zusammen, und ein Mittel könnte sie retten."),
    ("korruption", "II", "Korruption", "II — KORRUPTION", "Richard unterschreibt etwas, das er nie unterschreiben wollte."),
    ("vererbung", "III", "Vererbung", "III — VERERBUNG", "Nora macht weiter, wo ihr Vater aufgehört hat."),
]

# Nummer: (Akt, Titel, was passiert, Schlüsselsatz, was man danach weiß, Bilder)
# Schlüsselsatz: (wer, Anfang des Satzes im Drehbuch). Der ganze Satz kommt immer aus dem Drehbuch.
SZENEN = {
    0: (0, "Versuch 47", "Richard ist Arzt und forscht nachts im Keller an einem Mittel für seine todkranke Frau. Heute drückt er sich den grünen Pen zum ersten Mal in den eigenen Arm. Er überlebt. Morgen soll Eva es bekommen.",
        "Richard hängt ab jetzt selbst an dem Mittel. Das rächt sich in Szene 8.", ["00a"]),
    1: (1, "Die Kette", "Klara und Frank spenden regelmäßig Blut für Eva, weil im Ort nur sie dieselbe seltene Blutgruppe haben. Eva schenkt Klara zum Dank ihre Perlenkette. Frank lädt Nora zum Wandern ein, sie hat keine Zeit. Er umarmt sie trotzdem.",
        "Warum es später genau Klara und Frank trifft. Und dass Frank sie einfach umarmen durfte.", ["01a", "01b", "01c"]),
    2: (1, "0,8 oder 0,6", "Nora findet einen Fehler in der Rechnung ihres Vaters und zeigt ihm, was er anrichten würde: Bei 0,8 wird das Blut fest. Bei 0,6 wirkt es, aber jeden Tag, und man darf nie wieder aufhören.",
        "Die Regel des Films. Und dass Nora besser ist als ihr Vater.", ["02a", "02b"]),
    3: (1, "Ein Mann steigt ein", "Richards Antrag ist abgelehnt. Vor dem eigenen Haus setzt sich ein Fremder zu ihm ins Auto. Kessler hat selbst gegen ihn gestimmt und bietet ihm jetzt Räume, Leute und Geld. Oben am Fenster winkt Eva.",
        "Kessler hat die Not selbst gemacht, aus der er Richard dann hilft.", ["03a"]),
    4: (2, "Drei gute Wochen", "Das Mittel wirkt. Eva steht wieder am Herd, sie tanzt, Nora filmt. In Kesslers alter Kantine bekommt das Projekt ein Labor. Dann hustet Eva beim Tanzen Blut.",
        "Es hilft wirklich, aber nur ein paar Wochen. Das Video kommt in Szene 11 zurück.", ["04a", "04b"]),
    5: (2, "Zwei Namen", "Richard braucht etwas Stärkeres. Susan kennt einen Weg: Man spritzt es Gesunden mit demselben Blut und holt es mit dem Blut wieder heraus. Kessler muss nur fragen, wer das wäre. Richard schreibt Klara und Frank auf.",
        "Hier fällt Richard. Niemand hat ihn gezwungen, Kessler hat nur gewartet.", ["05a"]),
    6: (2, "Dass du nicht", "Eva merkt, dass jemand anderes für sie bezahlen soll. Neben dem Bett liegt noch die zu starke Spritze. Klappt es, braucht niemand mehr Klara und Frank. Klappt es nicht, auch nicht. Sie lässt ihn zudrücken und stirbt mitten im Satz.",
        "Eva wollte nicht, dass jemand für sie stirbt. Aber das Versprechen hört keiner zu Ende.", ["06a"]),
    7: (2, "Brötchen", "Nora kommt vom Bäcker und findet ihre Mutter. Auf dem Boden liegt die Spritze, auf dem Etikett steht 0,8. Genau die Zahl, die sie durchgestrichen hat.",
        "Nora weiß sofort, wer es war.", ["07a"]),
    8: (3, "Lass das Licht aus", "Eine Woche lang schließt Richard sich im Keller ein. Dann findet Nora den Ersatzschlüssel. Er hat aufgehört, das Mittel zu nehmen, und ist schwarz geworden. Als sie ihm helfen will, packt er sie. Dann ist er nicht mehr er selbst. Um zu überleben, sticht sie ihm die Spritze in den Hals, die er für sich selbst aufgezogen hatte.",
        "Nora tötet ihren Vater in Notwehr. Und sein Handabdruck auf ihrem Arm wird schwarz.", ["08a", "08b", "08c"]),
    9: (3, "Jeden Tag einen", "Kessler holt Nora ab. Der grüne Pen drängt das Schwarze zurück, aber nur bis morgen, und nur Kessler hat den Schlüssel zum Kühlschrank. Länger als drei Wochen geht es ohnehin nicht. Dann braucht sie Blut von einem der zwei Namen.",
        "Nora muss weitermachen, sonst endet sie wie ihr Vater.", ["09a"]),
    10: (3, "Eins, eins, null", "Auf einer Kassette hört Nora ihren Vater ein letztes Mal. Sie erfährt, dass Kessler ihm geraten hat, Eva einfach mehr zu geben. Sie hat die Nummer der Polizei schon getippt. Dann läuft ihr eine schwarze Ader in den Daumen.",
        "Sie könnte alles beenden, und es würde sie das Leben kosten. Sie streicht nur Franks Namen.", ["10a"]),
    11: (3, "Der Vorstand", "Kessler verkauft das Mittel an zwei kranke Vorstände und wirbt mit dem Video der toten Eva. Für die beiden will er Frank holen. Nora zieht die Spritzen voll, und beide fallen steif in die Sektgläser. Dann fasst sie Kessler ins Gesicht, hält den Schlüssel zum Kühlschrank über den Abfluss und sieht zu.",
        "Sie hätte Kessler retten können. Ab hier heißt sie Lilith.", ["11a", "11b", "11c", "11d"]),
    12: (3, "Es geht auch anders", "Frank hat Nora drei Tage gesucht und findet sie mit bewaffneten Männern und einem Foto von Klara. Er will die Polizei rufen. Daniel will ihn erschießen. Lilith rettet ihm das Leben und lässt ihn dafür ins Labor bringen.",
        "Frank kommt nur ins Labor, weil Lilith ihn nicht sterben lassen kann.", ["12a"]),
    13: (3, "Gib mir die Hand", "Frank liegt betäubt im Flur und streckt die Hand nach ihr aus. Lilith kann sie nicht nehmen, sonst steckt sie ihn an. Sie verspricht, ihn nicht allein zu lassen, und verbietet Susan, ihn anzufassen. Den Schlüssel lässt sie in ihrem Kittel am Haken. Kaum ist sie weg, legt Susan drei Spritzen statt einer hin.",
        "Das Versprechen, das sie in INFECTED auf der Brücke hält.", ["13a", "13b"]),
    14: (3, "Holt sie", "Der Kleinbus steht vor Klaras Haus. Oben macht sie das Fenster zu. Lilith nimmt Daniel die Pistole ab und redet sich ein, dass Klara morgen wieder zu Hause ist. Dann sagt sie denselben Satz wie ihr Vater auf der Kassette und gibt den Befehl. Schwarz. Ab hier läuft INFECTED.",
        "Der Film endet eine Sekunde vor dem Anfang von INFECTED.", ["14a", "14b"]),
}
ZITATE = {0: ("RICHARD", "Also ich zuerst"), 1: ("EVA", "Doch. Ich nehm"), 2: ("NORA", "Null sechs. Jeden Tag"), 3: ("KESSLER", "Ja klar. Bis das"), 4: ("KESSLER", "'ne Kantine"),
          5: ("KESSLER", "Und unten einmal"), 6: ("EVA", "Und du versprichst"), 7: ("NORA", "Mama?"), 8: ("RICHARD", "Nora. Ich krieg"), 9: ("KESSLER", "Bei mir."), 10: ("RICHARD", "Wenn ich jetzt aufh"),
          11: ("NORA", "Lilith."), 12: ("LILITH", "Nein, lass ihn"), 13: ("LILITH", "Ich hol dich hier"), 14: ("LILITH", "Morgen ist sie")}

# Bildfolge: der Satz, der bei diesem Bild wirklich fällt. Ohne Eintrag bekommt das zweite Bild den Schlüsselsatz der Szene.
BILDSATZ = {"01c": ("FRANK", "Ja, ich weiß."), "11b": ("VORSTAND", "Gibt das"), "11c": ("KESSLER", "Machen Sie auf."), "11d": ("NORA", "Lilith."),
            "13b": ("LIA", "Sie hat doch"), "14b": ("LILITH", "Holt sie.")}

# Wo jede Szene im Film anfängt (Sekunden), Szene 0 ist der Prolog. Nach einem neuen Schnitt anpassen.
FILM = "assets/v5/infected-origins-v5.mp4?v=2"          # Zahl bei jedem neuen Film erhöhen, sonst zeigen Browser noch den alten
FILMSTART = [0.1, 34.5, 95.4, 150.2, 186.8, 228, 275.8, 330.4, 358, 444, 498.2, 536.2, 649.7, 701.7, 754.5]

REGEL = [
    ("taeglich", "Jeden Tag ein wenig", "Das heilt. Aber nur ein paar Wochen, dann braucht man etwas Stärkeres. So geht es Eva und Nora."),
    ("aufhoeren", "Aufhören", "Man wird schwarz, ist nicht mehr man selbst und steckt jeden an, den man anfasst. So geht es Richard und später Frank."),
    ("zuviel", "Zu viel auf einmal", "Das Blut wird fest, und man ist sofort tot. So sterben Eva, der Vorstand und später Klara."),
]


def zitat(nr, gesucht=None):
    """Holt den Schlüsselsatz einer Szene (oder einen anderen Satz daraus) im aktuellen Wortlaut aus dem Drehbuch."""
    wer, anfang = gesucht or ZITATE[nr]
    t = MD.read_text(encoding="utf-8")
    szene = re.search(rf"^### {nr}\. .+?\n(.*?)(?=^### |^## |\Z)", t, re.S | re.M).group(1)
    for w, satz in re.findall(r"^\*\*([A-ZÄÖÜ]+)\*\*(?: \*\(.+?\)\*)?\n(.+)$", szene, re.M):
        if w == wer and satz.startswith(anfang):
            return wer.capitalize(), satz
    raise SystemExit(f"Schlüsselsatz für Szene {nr} nicht gefunden: {wer} … {anfang}")


def inline(s):
    s = E(s, quote=False)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    return re.sub(r"\*(.+?)\*", r"<em>\1</em>", s)


def abschnitt(titel):
    t = MD.read_text(encoding="utf-8")
    m = re.search(r"^## " + re.escape(titel) + r"\n(.*?)(?=^## |\Z)", t, re.S | re.M)
    if not m:
        raise SystemExit(f"Abschnitt fehlt im Drehbuch: {titel}")
    return re.sub(r"^---$", "", m.group(1), flags=re.M).strip()


def tabelle(block, klasse):
    zeilen = [[c.strip() for c in z.strip().strip("|").split("|")] for z in block.splitlines() if z.startswith("|")]
    kopf, rest = zeilen[0], zeilen[2:]
    h = "".join(f'<th scope="col">{inline(c)}</th>' for c in kopf)
    b = "".join("<tr>" + "".join(f'<td data-label="{E(kopf[i])}">{inline(c)}</td>' for i, c in enumerate(z)) + "</tr>" for z in rest)
    return f'<table class="{klasse}"><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table>'


def bild(name, pfad="", sizes="(min-width: 80rem) 76rem, 100vw", eager=False):
    b = BILDER[name]
    p = f"{pfad}assets/v5/{b['datei']}"
    return (f'<img src="{p}.webp" srcset="{p}-klein.webp {b["w"] // 2}w, {p}.webp {b["w"]}w" sizes="{sizes}" width="{b["w"]}" height="{b["h"]}" '
            f'alt="{E(b["zeigt"], quote=True)}" decoding="async" ' + ('fetchpriority="high">' if eager else 'loading="lazy">'))


def kopf(titel, beschreibung, aktiv, pfad=""):
    def link(ziel, text, key):
        return f'<li><a href="{pfad}{ziel}"{" aria-current=" + chr(34) + "page" + chr(34) if key == aktiv else ""}>{text}</a></li>'
    return f"""<!doctype html>
<html lang="de">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="{E(beschreibung, quote=True)}">
  <meta name="theme-color" content="#080a0d">
  <title>{E(titel)}</title>
  <link rel="stylesheet" href="{pfad}assets/site/origins-v4.css">
  <link rel="stylesheet" href="{pfad}assets/site/origins-v5.css">
  <script src="{pfad}assets/site/origins-{'v4' if aktiv == 'buch' else 'v5'}.js" defer></script>
</head>
<body>
  <a class="skip-link" href="#inhalt">Direkt zum Inhalt</a>
  <header class="site-header">
    <div class="site-header__inner">
      <a class="site-brand" href="{pfad}index.html">Infected <span>Origins</span></a>
      <nav class="site-nav" aria-label="Hauptnavigation">
        <ul>{link("index.html", "Geschichte", "start")}{link("index.html#film", "Film", "film")}{link("screenplay/infected-origins-v5.html", "Drehbuch", "buch")}</ul>
      </nav>
    </div>
  </header>
"""


def szenen_koepfe():
    t = MD.read_text(encoding="utf-8")
    return {int(n): s.strip() for n, s in re.findall(r"^### (\d+)\. (.+)$", t, re.M)}


def szene_html(nr, slug):
    akt, titel, text, merke, bilder = SZENEN[nr]
    wer, satz = zitat(nr)
    def knopf(n, gross):
        s = "(min-width: 80rem) 76rem, 100vw" if gross else "(min-width: 60rem) 38rem, 100vw"
        return f'<button class="frame" type="button" data-bild="{n}" aria-label="Bild {n} groß zeigen">{bild(n, sizes=s)}</button>'
    dreh = "".join(f"<dt>Bild {n}</dt><dd>{E(BILDER[n]['kamera'])}<br>{E(BILDER[n]['licht'])}</dd>" for n in bilder)
    rest = "".join(knopf(n, False) for n in bilder[1:])
    return f"""
<article class="sz sz--{min(len(bilder), 4)}" id="szene-{nr}" aria-labelledby="t-{nr}">
  {knopf(bilder[0], True)}
  <div class="sz__text">
    <header>
      <p class="sz__slug">{E(slug)}</p>
      <h3 id="t-{nr}">{f'<span class="sz__nr">{nr}</span> ' if nr else ""}{E(titel)}</h3>
    </header>
    <p>{E(text)}</p>
    <blockquote><p>„{E(satz)}“</p><footer>{E(wer)}</footer></blockquote>
    <p class="sz__merke">{E(merke)}</p>
    <details><summary>Kamera und Licht</summary><dl>{dreh}</dl></details>
  </div>
  {f'<div class="sz__rest">{rest}</div>' if rest else ''}
</article>"""


def start():
    koepfe = szenen_koepfe()
    fehlt = set(koepfe) ^ set(SZENEN)
    if fehlt:
        raise SystemExit(f"Szenen passen nicht zum Drehbuch: {fehlt}")
    logline = inline(" ".join(abschnitt("Logline").split()))
    akte = ""
    for i, (aid, num, name, _, satz) in enumerate(AKTE):
        sz = "".join(szene_html(n, koepfe[n]) for n in sorted(SZENEN) if SZENEN[n][0] == i)
        akte += f'<section class="akt" id="{aid}" aria-labelledby="{aid}-t"><header class="akt__kopf"><h2 id="{aid}-t">{f"<span>{num}</span> " if num else ""}{name}</h2><p>{satz}</p></header>{sz}</section>'
    regel = "".join(f'<li>{bild("regel_" + k, sizes="(min-width: 48rem) 24rem, 100vw")}<h3>{E(t)}</h3><p>{E(s)}</p></li>' for k, t, s in REGEL)
    figuren = "".join(f"<li>{inline(re.sub(r' — ', ' ', z[2:], count=1))}</li>" for z in abschnitt("Figuren").splitlines() if z.startswith("- "))
    plan = abschnitt("Drehplan für ein langes Wochenende")
    absaetze = [inline(" ".join(p.split())) for p in re.split(r"\n\s*\n", plan) if p.strip() and not p.lstrip().startswith("|")]
    kapitel = "".join(f'<li><button type="button" data-zeit="{s:g}"><span>{int(s) // 60}:{int(s) % 60:02d}</span> {f"{nr}. " if nr else "Prolog: "}{E(SZENEN[nr][1])}</button></li>' for nr, s in enumerate(FILMSTART))

    def bildsatz(nr, i, n):
        if i == 0:
            return SZENEN[nr][2]
        if i > 1 and n not in BILDSATZ:
            return ""
        wer, satz = zitat(nr, BILDSATZ.get(n))
        return f"„{satz}“ – {wer}"

    folge = [{"n": n, "src": f"assets/v5/{BILDER[n]['datei']}.webp", "alt": BILDER[n]["zeigt"], "sz": nr, "titel": SZENEN[nr][1],
              "text": bildsatz(nr, i, n)} for nr in sorted(SZENEN) for i, n in enumerate(SZENEN[nr][4])]
    return kopf("INFECTED ORIGINS: Die Geschichte in Bildern", "Das Prequel zu INFECTED als Bildgeschichte: Prolog und 14 Szenen, vom Kellerlabor bis zu Klaras Haus.", "start") + f"""
  <main id="inhalt">
    <section class="auf" aria-labelledby="titel">
      {bild(TITELBILD, sizes="100vw", eager=True)}
      <div class="auf__text">
        <h1 id="titel">Infected Origins</h1>
        <p class="auf__unter">Das Prequel zu INFECTED</p>
        <p class="auf__log">{logline}</p>
        <div class="hero__actions">
          <a class="btn" href="#film" data-zeit="0">Film ansehen</a>
          <button class="btn ghost" type="button" data-zeigen>Als Bildfolge zeigen</button>
          <a class="btn ghost" href="screenplay/infected-origins-v5.html">Drehbuch lesen</a>
        </div>
      </div>
    </section>

    <section class="teil film" id="film" aria-labelledby="film-t">
      <header class="teil__kopf"><h2 id="film-t">Der ganze Film</h2><p>Gut 13 Minuten, ab 18, am besten mit Kopfhörern. Alle Rollen sind mit künstlichen Stimmen vertont, der Text steht zusätzlich unten im Bild.</p></header>
      <video controls playsinline preload="metadata" width="1280" height="720" poster="assets/v5/film-poster.webp?v=2" src="{FILM}" aria-label="INFECTED ORIGINS, der ganze Film"></video>
      <ol class="kapitel" aria-label="Zu einer Szene springen">{kapitel}</ol>
    </section>

    <section class="teil" aria-labelledby="regel-t">
      <header class="teil__kopf"><h2 id="regel-t">Die eine Regel</h2><p>Das grüne Mittel heilt wirklich. Aber wer einmal damit anfängt, kommt nicht mehr davon los.</p></header>
      <ul class="regel">{regel}</ul>
    </section>

    {akte}

    <section class="teil" aria-labelledby="an-t">
      <header class="teil__kopf"><h2 id="an-t">Was INFECTED jetzt erklärt</h2><p>Links steht, was man im Hauptfilm sieht. Rechts, woher es kommt.</p></header>
      {tabelle(abschnitt("Was danach in „INFECTED“ einen neuen Sinn bekommt"), "tafel anschluss")}
    </section>

    <section class="teil" aria-labelledby="fig-t">
      <header class="teil__kopf"><h2 id="fig-t">Die Figuren</h2></header>
      <figure class="reihe">{bild("figuren")}</figure>
      <ul class="figuren">{figuren}</ul>
    </section>

    <section class="teil" aria-labelledby="dreh-t">
      <header class="teil__kopf"><h2 id="dreh-t">Drehplan für ein langes Wochenende</h2><p>Drei Drehorte: ein Haus mit Keller, die gefliesten Räume aus INFECTED, ein Hof mit Straße. Höchstens sieben Leute in einer Szene.</p></header>
      {tabelle(plan, "tafel plan")}
      <div class="plan__text">{"".join(f"<p>{a}</p>" for a in absaetze)}</div>
    </section>
  </main>

  <dialog class="buehne" id="buehne" aria-label="Bildfolge">
    <img alt="">
    <div class="buehne__leiste">
      <div class="buehne__text"><p class="buehne__titel"></p><p class="buehne__satz"></p></div>
      <div class="buehne__tasten"><span class="buehne__zahl" aria-live="polite"></span><button type="button" data-weg="-1" aria-label="Vorheriges Bild">←</button><button type="button" data-weg="1" aria-label="Nächstes Bild">→</button><button type="button" data-zu aria-label="Schließen">✕</button></div>
    </div>
  </dialog>
  <script type="application/json" id="folge">{json.dumps(folge, ensure_ascii=False).replace("</", "<\\/")}</script>

  <footer class="site-footer"><div class="container">Drehbuch v5. Die alte Fassung: <a href="screenplay/infected-origins-v4.html">Drehbuch v4</a>, <a href="bilder.html">Bilder v4</a></div></footer>
</body>
</html>
"""


def koerper(zeilen):
    """Regieanweisungen und Dialoge einer Szene."""
    out = []
    bloecke = [b.strip().split("\n") for b in re.split(r"\n\s*\n", "\n".join(zeilen)) if b.strip() and b.strip() != "---"]
    for b in bloecke:
        m = re.fullmatch(r"\*\*([A-ZÄÖÜ]+)\*\*(?: \*(\(.+?\))\*)?", b[0])
        if m and len(b) > 1:
            zusatz = f'<p class="paren">{E(m.group(2))}</p>' if m.group(2) else ""
            out.append(f'<div class="dialogue"><p class="cue">{m.group(1)}</p>{zusatz}<p class="line">{inline(" ".join(b[1:]))}</p></div>')
        else:
            t = " ".join(b)
            ganz = re.fullmatch(r"\*([^*].*[^*])\*", t)
            out.append(f'<p class="dir em">{inline(ganz.group(1))}</p>' if ganz else f'<p class="dir">{inline(t)}</p>')
    return "\n".join(out)


def buch():
    t = MD.read_text(encoding="utf-8")
    spiel = re.search(r"Spielzeit: (.+?)\*", t).group(1)
    nav = teile = ""
    for i, (aid, num, name, ueberschrift, _) in enumerate(AKTE):
        block = abschnitt(ueberschrift)
        voll = f"{num} · {name}" if num else name
        links = sz = ""
        for nr, slug, inhalt in re.findall(r"^### (\d+)\. (.+?)\n(.*?)(?=^### |\Z)", block, re.S | re.M):
            n = int(nr)
            links += f'<li><a href="#scene-{n}" data-scene-link>{f"{n}. " if n else ""}{E(SZENEN[n][1])}</a></li>'
            sz += (f'<section class="scene" id="scene-{n}" data-scene data-act="{aid}" aria-labelledby="scene-{n}-t"><h3 class="slug" id="scene-{n}-t">{f'<span class="scene__number">{n}.</span> ' if n else ""}{E(slug)}</h3>'
                   f'<figure class="scene-image">{bild(SZENEN[n][4][0], "../", "(min-width: 64rem) 50rem, 100vw")}</figure>{koerper(inhalt.splitlines())}</section>')
        nav += f'<li><a class="act" href="#{aid}" data-act-link>{voll}</a><ol>{links}</ol></li>'
        teile += f'<section class="act-block" id="{aid}" aria-labelledby="{aid}-t"><header class="act-divider"><h2 id="{aid}-t">{voll}</h2></header>{sz}</section>'
    figuren = "".join(f"<li>{inline(z[2:])}</li>" for z in abschnitt("Figuren").splitlines() if z.startswith("- "))
    return kopf("INFECTED ORIGINS: Drehbuch v5", "Das vollständige Drehbuch v5 zu INFECTED ORIGINS, dem Prequel zu INFECTED.", "buch", "../") + f"""
  <progress class="reading-progress" data-reading-progress max="100" value="0"><span class="visually-hidden">Lesefortschritt</span></progress>
  <div class="reader-layout">
    <aside class="scene-nav" id="scene-navigation" data-scene-nav aria-label="Szenennavigation"><h2 class="scene-nav__title" data-scene-nav-title>Szenen</h2><ol>{nav}</ol></aside>
    <button class="scene-nav-scrim" data-scene-nav-scrim aria-label="Szenennavigation schließen"></button>
    <button class="scene-nav-toggle" data-scene-nav-toggle data-label-open="Szenen öffnen" data-label-close="Szenen schließen">Szenen</button>
    <main class="screenplay-main" id="inhalt" data-drawer-inert>
      <div class="screenplay-wrap">
        <section class="screenplay-cover" aria-labelledby="buch-t">
          <h1 id="buch-t">Infected Origins</h1>
          <p class="screenplay-cover__subtitle">{inline(" ".join(abschnitt("Logline").split()))}</p>
          <div class="screenplay-meta"><span>Drehbuch v5</span><span>Prolog und {len(SZENEN) - 1} Szenen</span><span>{E(spiel)}</span></div>
          <div class="screenplay-actions"><a class="btn" href="../index.html">Geschichte in Bildern</a><a class="btn ghost" href="infected-origins-v5.md">Als Markdown</a></div>
        </section>
        <details class="dramatis-personae"><summary>Figuren</summary><ul>{figuren}</ul></details>
        <article class="screenplay" data-screenplay>{teile}
          <section class="screenplay-end"><h2 class="screenplay-end__title">Weiter mit INFECTED</h2></section>
        </article>
      </div>
    </main>
  </div>
</body>
</html>
"""


if __name__ == "__main__":
    for ziel, text in ((ROOT / "index.html", start()), (ROOT / "screenplay" / "infected-origins-v5.html", buch())):
        ziel.write_text(text, encoding="utf-8", newline="\n")
        print(ziel.relative_to(ROOT), len(text) // 1024, "KB")
