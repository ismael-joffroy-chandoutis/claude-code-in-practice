<picture><source media="(prefers-color-scheme: dark)" srcset="banner.svg"><img src="banner-light.svg" alt="Claude Code, in practice" width="100%"></picture>

[English](README.md) · [Français](README.fr.md)

# Claude Code, en pratique

Comment une personne fait tourner Claude Code comme la couche d'exploitation d'un atelier : films en postproduction, recherche, mails, une flotte de machines. La page mesure la méthode plutôt que le volume : sessions avec un humain et sessions qui tournent seules, sous-agents, travail en parallèle, outils appelés par l'agent, modèles qui répondent, et les garde-fous qui l'empêchent d'envoyer quoi que ce soit à une personne sans un go humain.

<img src="monde.jpg" alt="image-monde" width="100%">

**Page :** https://ismael-joffroy-chandoutis.github.io/claude-code-in-practice/

Construit par Ismaël Joffroy Chandoutis, artiste et cinéaste, avec Claude Code.

## Ce qui est mesuré

Chiffres mensuels, mois terminés seulement, tirés des journaux de sessions de la machine principale (depuis juin 2026) :

- sessions avec un humain, sessions planifiées ou de bots, sessions de sous-agents ;
- sessions ouvertes au même moment (médiane et jour le plus chargé de chaque mois) ;
- appels d'outils par outil (tous les connecteurs regroupés sous MCP) ;
- part des réponses par famille de modèles ;
- mode de permission de chaque message (contourné, mode auto avec classifieur, demander d'abord) ;
- le journal de la barrière d'envoi : tentatives bloquées, envois autorisés, tentatives de toucher au verrou ;
- le nombre d'entrées du registre des pannes silencieuses.

Le volume de tokens et le rang viennent en direct de [viberank](https://www.viberank.app/profile/ismael-joffroy-chandoutis) à chaque visite. Le coût y est un équivalent au tarif de l'API, pas ce qui a été payé.

## Ce qui ne quitte jamais la machine

L'extracteur ne lit que des métadonnées : horodatage, modèle, nombre de tokens, noms d'outils, session de sous-agent ou non. Il ne lit jamais le texte des messages. Les noms de projets, les heures de la journée et le diagnostic tiré des mêmes données restent dans `private/`, qui n'est pas dans ce dépôt. Avant d'écrire quoi que ce soit dans `site/data/`, `scripts/update.sh` s'arrête s'il trouve un chemin, une adresse mail, une IP interne ou un terme d'une liste d'exclusion locale.

## Le faire tourner sur ses propres journaux

```bash
scripts/update.sh            # calcule site/data/*.json depuis ~/.claude/projects, ne pousse rien
python3 -m http.server --directory site
```

`scripts/update.sh --push` commite et pousse les nouveaux agrégats ; sur la machine de l'auteur, il tourne le 2 de chaque mois et ne publie que les mois terminés : les données ne disent jamais quels jours ni à quelles heures on a travaillé.

## Notes

- [Cinq primitives, et la règle que chaque incident a laissée](always-on.fr.md) : les cinq primitives de « Building always-on agents » d'Anthropic (novembre 2026), comparées à cette installation, un incident par règle.

## Licence

Code MIT. Textes et graphiques CC BY 4.0.

---

État vérifié au 4 novembre 2026.

Ismaël Joffroy Chandoutis, 2026. Code sous licence [MIT](LICENSE), textes et graphiques sous CC BY 4.0.

Par [Ismaël Joffroy Chandoutis](https://ismaeljoffroychandoutis.com).
