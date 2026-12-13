[English](always-on.md) · [Français](always-on.fr.md)

# Cinq primitives, et la règle que chaque incident a laissée

Le 13 novembre 2026, Anthropic a publié [« Building always-on agents »](https://claude.com/blog/building-always-on-agents) (William Hu). Selon l'article, un agent « toujours actif » est une suite de courts passages séparés par de longues attentes, qui garde son état et agit sans qu'on le surveille. Il repose sur cinq primitives : une file d'événements, des minuteurs, une mémoire, des permissions et une boîte d'envoi.

Cette page reprend ces cinq primitives et les compare à l'installation décrite dans ce dépôt : un atelier de cinéma où Claude Code tourne de jour comme de nuit, sur plusieurs machines, depuis juin 2026. Chaque règle de l'installation a une date et un incident d'origine. Les incidents sont décrits sans nom de personne ni de projet.

## 1. Boîte d'envoi : rien ne part vers une personne sans un go

C'est la primitive la plus travaillée ici, parce que c'est la seule dont l'erreur ne se rattrape pas. L'article conseille de « start quiet and then earn more of the user's attention over time ». L'installation a ajouté cinq règles, une par incident.

- **Le go nomme l'acte.** En septembre, un message de deux mots qui désignait un chantier a été lu comme l'autorisation d'envoyer un mail portant le même nom, et le mail est parti vers six personnes sans relecture. Depuis, seule la phrase « go envoi \<nom\> » arme un envoi.
- **Un envoi programmé est idempotent.** En juillet, le même message est parti trois fois. Depuis, un marqueur est posé au premier succès et tout renvoi est refusé tant qu'il existe.
- **Un essai à blanc ne peut pas envoyer.** En octobre, deux essais censés être à blanc sont partis pour de vrai, parce que le mode « à blanc » dépendait d'une variable d'environnement effacée au lancement. Depuis, un script n'envoie que s'il reçoit l'argument `--envoi-reel`.
- **Un texte différé relit la boîte avant de partir.** En septembre, un texte a été préparé à midi et validé à 15 h, alors que le destinataire avait écrit entre-temps. Depuis, une garde de fraîcheur cherche tout message du destinataire, et des organismes cités, arrivé depuis l'armement. S'il y en a un, le script s'abstient et le signale.
- **Le rythme est celui de qui reçoit.** En septembre, quatre mails sont partis en douze heures vers des proches qui traversaient une période difficile. Depuis, la règle est d'un envoi par jour au plus vers une même personne, et cet envoi porte l'état du dossier plutôt que la dernière trouvaille.

Le journal de la barrière d'envoi est publié chaque mois sur la [page](https://ismael-joffroy-chandoutis.github.io/claude-code-in-practice/). Novembre 2026 : 272 envois autorisés après un go, 66 tentatives bloquées.

## 2. Permissions : ce qui demande un humain, et rien d'autre

L'article : « Permissions are where always-on agents carry the most risk ».

Ici, le mode auto tourne avec un classifieur. Une courte liste d'actes exige un go nommé : envoi vers une personne, destruction, copie de données, API payante, dépôt à un guichet. Tout le reste se fait sans demander.

- **Une copie de données est un acte.** En novembre, une session déléguée a lancé une copie annoncée à 29 Go, qui a écrit 1 950 Go sur un disque de sauvegarde. Depuis, une session déléguée ne copie ni ne déplace aucune donnée sans go, quoi que dise son brief. La quantité attendue est annoncée avant, puis contrôlée pendant et à la fin.
- **La nuit prépare.** Les sessions de nuit tournent sans outils d'envoi, chacune avec un seul dossier où écrire.

Ce qui manque encore : l'appel d'outil différé par un hook, que décrit l'article. L'action se met en attente, une carte de validation s'ouvre, et la réponse revient comme un événement. Ici, la session s'arrête et notifie le téléphone. Il a fallu une règle pour cela aussi : en août, une session qui attendait une réponse n'a déclenché aucune alerte, car la notification était liée à l'appel d'un outil et non à l'état « en attente ».

## 3. Minuteurs : vérifier l'effet

Les tâches planifiées tournent sous launchd, avec leurs scripts et leurs journaux dans le dossier personnel, et sous `/loop` à l'intérieur des sessions.

- **Un label chargé ne prouve rien.** Une tâche peut apparaître dans `launchctl list` sans jamais s'exécuter. Avant de laisser seul un envoi programmé, on le déclenche à la main avec un faux marqueur et on lit dans le journal qu'il a bien refusé.
- **Un script qui se désarme lui-même meurt à cet instant.** En septembre, un script appelait `launchctl bootout` sur son propre label avant de faire son ménage. Depuis, le ménage passe avant et le désarmement vient en dernier.
- **Une tâche de session meurt avec la session.** En octobre, un mail programmé par une tâche interne à la session n'est jamais parti. L'autorisation avait expiré à l'heure prévue, la session était fermée, et rien ne l'a signalé. Depuis, un envoi différé passe par la programmation native du service de mail, ou par un script launchd avec garde de fraîcheur.

## 4. Mémoire : un fichier par fait, et un commit par modification

L'article conseille de ne garder que « what the agent can't look up again ». La mémoire suit la même règle : un fichier par fait, un index d'une ligne par fichier, et rien de ce que le code ou l'historique git disent déjà.

- **Ce qui n'est pas commité peut disparaître.** En novembre, une synchronisation automatique mettait de côté les fichiers non commités avant de récupérer les changements, et les jetait au moindre conflit : une correction a disparu en dix minutes. Depuis, éditer un fichier de configuration et le commiter forment un seul geste.
- **Un disque démonté efface la mémoire sans le dire.** En septembre, une heure a été perdue à chercher la panne d'un outil, alors que le disque où vivent la mémoire et les projets s'était démonté. Les liens symboliques étaient morts et chaque outil le signalait par une erreur trompeuse. Depuis, on vérifie le montage avant de déboguer le logiciel.

## 5. File d'événements : la primitive qui manque

L'article propose une file durable unique : les webhooks, les tâches planifiées et les jobs y écrivent, et un seul worker la lit en regroupant les événements en attente. Il n'y en a pas ici. La boîte mail, les messageries, GitHub et l'agenda sont lus chacun par son propre script, à son propre rythme.

C'est l'origine de plusieurs incidents. En septembre, une note vocale et un mail importants sont restés six jours sans être lus, parce que les recherches par mots-clés ne les trouvaient pas. En novembre, une veille de réponses s'est arrêtée à 7 h 45, alors que la réponse est arrivée à 8 h 23. Une file unique aurait rendu ces deux événements visibles au même endroit.

## Ce que l'article ne nomme pas : le silence

L'article envisage qu'un crash perde un événement. Ici, l'échec le plus fréquent est un automatisme qui ne fait rien sans le signaler. Un script de notification lancé hors session rendait un code de succès alors que tous ses canaux étaient coupés. Une veille s'arrêtait avant la réponse. Une tâche existait sans jamais s'exécuter.

Depuis août 2026, chacun de ces cas porte le mot « silencieux » et entre dans un registre : 148 entrées à ce jour, regroupées en trois motifs :
- on vérifie le lancement et pas l'effet ;
- le contexte implicite n'est jamais testé absent ;
- le silence de « rien à faire » ressemble au silence de « j'ai échoué ».

Tout automatisme passe une seule question : s'il ne fait rien, qu'est-ce qu'on voit ? Si la réponse est « rien », la correction consiste à créer le signal.

---

État au 13 décembre 2026. Texte sous licence CC BY 4.0.
