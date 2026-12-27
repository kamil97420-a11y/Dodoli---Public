# Studio local : ComfyUI sur ta machine, sans service en ligne

Décision du 27/12/2026 (demande de Kamil) : un studio local, gratuit et open source, sans API en ligne. Il s'ajoute
aux outils Higgsfield, qui restent en place mais ne sont pas utilisés par ce studio.

## Ce qu'il fait, et ne fait pas

- Lit `production/epNN/plans.json`, part de l'image de référence du **premier** personnage d'un plan, rend des segments
  de 3 s (`--segment`), les raccorde, sort en 1280×720, 24 images/s, sans son.
- Tout va dans `travail/studio/` (hors git). Rien n'est inscrit au registre, rien n'est déclaré conforme.
- Limites : un seul personnage a son image (les autres sont décrits en mots) ; le décor de l'image de référence
  peut rester à l'écran ; les accessoires et les décors n'ont pas d'image ; un segment qui repart du précédent
  peut dériver ; le modèle (Wan 2.1 1.3B distillé) est petit. La fidélité à plusieurs personnages demande un modèle
  d'image à références (ex. Qwen-Image-Edit 2511, Apache 2.0), trop lourd pour une machine sans carte graphique.

## Modèles (Apache 2.0, usage commercial permis ; vérifié le 27/12/2026)

| Fichier | Taille |
|---|---|
| `causal_forcing-framewise.safetensors` (base Wan 2.1 T2V 1.3B) | 5,7 Go |
| `umt5_xxl_fp8_e4m3fn_scaled.safetensors` (lecture du texte) | 6,7 Go |
| `wan_2.1_vae.safetensors` | 0,25 Go |

ComfyUI est sous GPL-3 : on l'utilise, on ne le recopie pas dans ce dépôt. Essayé avec le commit `3640a9f`.
Prévoir 16 Go de mémoire vive et 20 Go de disque. `--cache-none` libère le lecteur de texte avant le calcul : sans lui,
un segment de 5 s (81 images) sature 15 Go, même avec ce réglage.
Avec la version portable Windows, ajouter `--cache-none --offline` à la ligne de lancement du fichier `.bat`.

## Installer sur ton poste

Windows : télécharger la version « portable » de ComfyUI sur https://github.com/comfyanonymous/ComfyUI/releases,
la décompresser, puis la mettre à jour avec le script fourni dans son dossier `update`.

Linux :

```bash
git clone https://github.com/comfyanonymous/ComfyUI && cd ComfyUI
python -m venv venv && . venv/bin/activate && pip install -r requirements.txt
python main.py --listen 127.0.0.1 --offline --cache-none      # ajouter --cpu sans carte graphique
```

Puis, depuis ce dépôt (il faut aussi `ffmpeg`) :

```bash
python outils/studio.py installer --comfy CHEMIN/ComfyUI   # 12,7 Go, une fois ; empreintes vérifiées
python outils/studio.py plan                               # aperçu de la scène d'une minute
python outils/studio.py scene                              # ComfyUI démarré ; reprend si on l'interrompt
python outils/studio.py scene --largeur 832 --hauteur 480  # plus net, plus long
```
