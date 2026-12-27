#!/usr/bin/env python3
"""Le prompt d'un plan se compose ICI et nulle part ailleurs : construire.py pour l'aperçu, rendu.py pour l'envoi.

Forme : un seul bloc de texte à sections nommées, dans l'ordre du guide Seedance de Higgsfield
(GLOBAL STYLE, CHARACTERS, PROPS, LOCATION, SHOT, LIGHTING, SPEECH). Chaque règle vient d'une mesure de l'ancien
projet ou d'une consigne de l'outil ; la source est dans docs/heritage.md.
"""
import json, re
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
SERRE = r"close|macro|insert"          # cadrages serrés : on nomme le sol, pas le panorama

def _json(rel):
    return json.loads((RACINE / rel).read_text(encoding="utf-8"))

SERIE = _json("canon/serie.json")
PERSOS = _json("canon/personnages.json")
PAR_ELEMENT = {p["element"]: p for p in PERSOS}
VOIX = {r: (p, i) for p in PERSOS for i, r in enumerate(p["repliques"])}      # « CHOKA » -> (personnage, rang)
ACCESSOIRES = _json("canon/accessoires.json")
LIEUX = _json("canon/lieux.json")

def nombre(x, decimales=2):
    return f"{x:.{decimales}f}".rstrip("0").rstrip(".")

def phrase(texte):
    return texte[0].upper() + texte[1:] + ("" if texte.endswith(".") else ".")

def etiquette(perso, action):
    """L'étiquette courte du personnage. Une couleur qui varie n'est donnée qu'une fois : par l'action si elle la
    nomme, sinon par la couleur de base."""
    variable = perso.get("couleur_variable")
    if variable and not re.search(variable["motif"], action, re.I):
        return f"{perso['etiquette_en']}, {variable['par_defaut']}"
    return perso["etiquette_en"]

def distribution(elements):
    """« Characters present in frame: A, B, exactly 2, the complete cast of this shot » : la liste se ferme par
    un compte, qui se dessine, et jamais par une interdiction."""
    noms = [n for e in elements for n in PAR_ELEMENT[e]["noms_en"]]
    effectifs = [PAR_ELEMENT[e]["effectif"] for e in elements]
    compte = f"exactly {sum(effectifs)}, " if all(effectifs) else ""
    return f"Characters present in frame: {', '.join(noms)}, {compte}the complete cast of this shot"

def locuteur(replique):
    perso, rang = VOIX[replique]
    return perso, (perso["noms_en"][rang] if len(perso["noms_en"]) == len(perso["repliques"]) else perso["nom_en"])

PARTS = ((1.0, "the same"), (0.85, "a little shorter"), (0.75, "three quarters"), (0.66, "two thirds"), (0.5, "half"),
         (0.33, "a third"), (0.25, "a quarter"), (0.1, "a tenth"))

def tailles(elements):
    """Les tailles relatives, en mots et contre le plus grand : « Heights compared with Dodoli: Ti-Jacques two thirds. »
    Un décimal (« 0.62 ») ne se dessine pas ; une fraction nommée, si."""
    if len(elements) < 2:
        return ""
    grand = max(elements, key=lambda e: PAR_ELEMENT[e]["taille_relative"])
    autres = [PAR_ELEMENT[e]["nom_en"] + " "
              + min(PARTS, key=lambda x: abs(x[0] - PAR_ELEMENT[e]["taille_relative"] / PAR_ELEMENT[grand]["taille_relative"]))[1]
              for e in elements if e != grand]
    return f"Heights compared with {PAR_ELEMENT[grand]['nom_en']}: " + ", ".join(autres) + "."

def elements_de(action):
    connus = [e for e in PAR_ELEMENT if re.search("@" + e + r"\b", action)]
    return connus, [m for m in re.findall(r"@(\w+)", action) if m not in PAR_ELEMENT]

def pieces(duree, camera, action, plaque, lumiere, repliques):
    """Les morceaux du prompt d'un bloc. `repliques` : [(LOCUTEUR, texte, seconde dans le bloc)]."""
    els, _ = elements_de(action)
    texte = action
    for e in sorted(els, key=len, reverse=True):
        texte = re.sub("@" + e + r"\b", PAR_ELEMENT[e]["nom_en"], texte)
    lieu = LIEUX["plaques"][plaque]
    proche = lieu.get("pres") or lieu["en"].split(",")[0]
    paroles = []
    for qui, dit, seconde in repliques:
        if qui in VOIX and VOIX[qui][0]["element"] in els:          # hors champ : la voix se pose au mixage
            paroles.append(f"At {nombre(seconde, 1)}s {locuteur(qui)[1]} says in {SERIE['langue_des_bouches']}: "
                           f"“{dit}”")
    return dict(
        style=SERIE["style_prompt"],
        personnages=[dict(element=e, nom=PAR_ELEMENT[e]["nom_en"], etiquette=etiquette(PAR_ELEMENT[e], action),
                          verbe="is" if PAR_ELEMENT[e]["effectif"] == 1 else "are") for e in els],
        distribution=distribution(els) if els else "",
        tailles=tailles(els),
        accessoires=[dict(element=a["element"], nom=a["nom_en"], descripteur=a["descripteur_en"])
                     for a in ACCESSOIRES if re.search(a["motif"], action, re.I)],
        decor=plaque,
        lieu=proche if re.search(SERRE, camera, re.I) else lieu["en"],
        plan=f"SHOT 1, single continuous shot, {duree} s: {camera[0].upper() + camera[1:]}. {texte}",
        lumiere=LIEUX["lumieres"][lumiere],
        paroles=paroles,
        fin=SERIE["consigne_fin"])

def composer(c, jointes=(), image_de_depart=False, image_fixe=False):
    """Le texte envoyé. `jointes` : les éléments dont une image part avec l'envoi, dans l'ordre où elles partent.

    Une image jointe n'est pas redécrite : elle est nommée (« @Image 2 is… ») et l'on dit à quoi elle sert.
    Avec une image de départ, le cadre est déjà donné : on ne décrit que ce qui s'y passe.
    `image_fixe` : l'image clé d'un plan. Ni durée ni réplique : un texte entre guillemets risque d'y être écrit."""
    rang = {e: i for i, e in enumerate(jointes, 1)}
    image = lambda e: f"@Image {rang[e]}"
    p = [("Single still frame: the opening moment of the shot. " if image_fixe else "") + "GLOBAL STYLE: " + c["style"]
         + (f" {image('STYLE')} is the style reference: same rendering and colour quality." if "STYLE" in rang else "")]
    if image_de_depart:
        p.append("The first frame is given: keep its characters, colours and setting.")
    if c["personnages"]:
        s = [f"{image(x['element'])} is {x['nom']}, {x['etiquette']}." if x["element"] in rang
             else (f"{x['nom']} {x['verbe']} {x['etiquette']}." if not image_de_depart else "") for x in c["personnages"]]
        if any(x["element"] in rang for x in c["personnages"]):
            s.append(SERIE["consigne_reference"])
        s.append(c["distribution"] + ".")
        if c["tailles"] and not image_de_depart:
            s.append(c["tailles"])
        p.append("CHARACTERS: " + " ".join(filter(None, s)))
    accessoires = [f"{image(a['element'])} is {a['nom']}." if a["element"] in rang
                   else (phrase(a["descripteur"]) if not image_de_depart else "") for a in c["accessoires"]]
    if any(accessoires):
        p.append("PROPS: " + " ".join(filter(None, accessoires)))
    if not image_de_depart:
        p.append("LOCATION: " + (f"{image(c['decor'])} shows this place: " if c["decor"] in rang else "") + c["lieu"] + ".")
    p.append(re.sub(r"^SHOT 1, single continuous shot, \d+ s:", "FRAME:", c["plan"]) if image_fixe else c["plan"])
    if not image_de_depart:
        p.append("LIGHTING: " + c["lumiere"] + ".")
    if c["paroles"] and not image_fixe:
        p.append("SPEECH: " + " ".join(c["paroles"]))
    p.append(c["fin"])
    return re.sub(r"\s+", " ", " ".join(p)).replace('"', "'").replace("%", " percent").strip()


def composer_local(c):
    """Le texte pour un petit modèle vidéo local : des phrases qui décrivent, sans sections ni répliques.

    Le modèle local ne connaît aucun nom et ne reçoit que l'image de départ : chaque personnage est donc décrit."""
    p = [f"{x['nom']} {x['verbe']} {x['etiquette']}." for x in c["personnages"]]
    p.append(re.sub(r"^SHOT 1, single continuous shot, \d+ s: ", "", c["plan"]))
    p += [phrase(a["descripteur"]) for a in c["accessoires"]]
    p += [phrase(c["lieu"]), phrase(c["lumiere"]), c["style"]]
    return re.sub(r"\s+", " ", " ".join(p)).strip()
