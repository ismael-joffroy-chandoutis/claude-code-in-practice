[English](always-on.md) · [Français](always-on.fr.md)

# Cinq primitives, et les garde-fous qui vont avec

Le 13 novembre 2026, Anthropic a publié [« Building always-on agents »](https://claude.com/blog/building-always-on-agents) (William Hu). Selon l'article, un agent « toujours actif » est une suite de courts passages séparés par de longues attentes, qui garde son état et agit sans qu'on le surveille. Il repose sur cinq primitives : une file d'événements, des minuteurs, une mémoire, des permissions et une boîte d'envoi.

Cette page reprend ces cinq primitives et les compare à l'installation décrite dans ce dépôt : un atelier de cinéma où Claude Code tourne de jour comme de nuit, sur plusieurs machines, depuis juin 2026. Chaque règle de l'installation répond à un risque précis, décrit ci-dessous.

## 1. Boîte d'envoi : rien ne part vers une personne sans un go

C'est la primitive la plus travaillée ici, parce que c'est la seule dont l'erreur ne se rattrape pas. L'article conseille de « start quiet and then earn more of the user's attention over time ». L'installation y ajoute cinq règles, chacune contre un risque.

- **Le go nomme l'acte.** Risque : qu'un mot court, qui désigne aussi un chantier ou un fichier, soit lu comme l'autorisation d'envoyer. Seule la phrase « go envoi \<nom\> » arme un envoi. Tout autre « go » demande confirmation.
- **Un envoi programmé est idempotent.** Risque : qu'une relance automatique renvoie un message déjà parti. Un marqueur est posé au premier succès, et tout renvoi est refusé tant qu'il existe.
- **Un essai à blanc ne peut pas envoyer.** Risque : qu'un mode « à blanc » qui dépend d'une variable d'environnement disparaisse au lancement. Un script n'envoie que s'il reçoit l'argument `--envoi-reel`. Sans lui, il contrôle tout et s'arrête.
- **Un texte différé relit la boîte avant de partir.** Risque : qu'un texte écrit le matin soit dépassé l'après-midi. Une garde de fraîcheur cherche tout message du destinataire, et des organismes cités, arrivé depuis l'armement. S'il y en a un, le script s'abstient et le signale.
- **Le rythme est celui de qui reçoit.** Risque : qu'un outil qui produit vite envoie plus que ce qu'une personne peut lire. Au plus un envoi par jour vers une même personne, et cet envoi porte l'état du dossier plutôt que la dernière trouvaille.

Le journal de la barrière d'envoi est publié chaque mois sur la [page](https://ismael-joffroy-chandoutis.github.io/claude-code-in-practice/). Novembre 2026 : 272 envois autorisés après un go, 66 tentatives bloquées.

## 2. Permissions : ce qui demande un humain, et rien d'autre

L'article : « Permissions are where always-on agents carry the most risk ».

Ici, le mode auto tourne avec un classifieur. Une courte liste d'actes exige un go nommé : envoi vers une personne, destruction, copie de données, API payante, dépôt à un guichet. Tout le reste se fait sans demander.

- **Une copie de données est un acte.** En novembre, une session déléguée a lancé une copie annoncée à 29 Go, qui a écrit 1 950 Go sur un disque de sauvegarde. Depuis, une session déléguée ne copie ni ne déplace aucune donnée sans go, quoi que dise son brief. La quantité attendue est annoncée avant, puis contrôlée pendant et à la fin.
- **La nuit prépare.** Les sessions de nuit tournent sans outils d'envoi, chacune avec un seul dossier où écrire.

Ce qui manque encore : l'appel d'outil différé par un hook, que décrit l'article. L'action se met en attente, une carte de validation s'ouvre, et la réponse revient comme un événement. Ici, la session s'arrête et notifie le téléphone. Point technique : la notification est liée à l'appel d'un outil, pas à l'état « en attente ». La session appelle donc l'outil de notification avant de s'arrêter.

## 3. Minuteurs : vérifier l'effet

Les tâches planifiées tournent sous launchd, avec leurs scripts et leurs journaux dans le dossier personnel, et sous `/loop` à l'intérieur des sessions.

- **Un label chargé ne prouve rien.** Une tâche peut apparaître dans `launchctl list` sans jamais s'exécuter. Avant de laisser seul un envoi programmé, on le déclenche à la main avec un faux marqueur et on lit dans le journal qu'il a bien refusé.
- **Un script qui se désarme lui-même meurt à cet instant.** En septembre, un script appelait `launchctl bootout` sur son propre label avant de faire son ménage. Depuis, le ménage passe avant et le désarmement vient en dernier.
- **Une tâche de session meurt avec la session.** Une tâche planifiée à l'intérieur d'une session disparaît quand la session se ferme, sans rien signaler. Un envoi différé passe donc par la programmation native du service de mail, ou par un script launchd avec garde de fraîcheur.

## 4. Mémoire : un fichier par fait, et un commit par modification

L'article conseille de ne garder que « what the agent can't look up again ». La mémoire suit la même règle : un fichier par fait, un index d'une ligne par fichier, et rien de ce que le code ou l'historique git disent déjà.

- **Ce qui n'est pas commité peut disparaître.** En novembre, une synchronisation automatique mettait de côté les fichiers non commités avant de récupérer les changements, et les jetait au moindre conflit : une correction a disparu en dix minutes. Depuis, éditer un fichier de configuration et le commiter forment un seul geste.
- **Un disque démonté efface la mémoire sans le dire.** En septembre, une heure a été perdue à chercher la panne d'un outil, alors que le disque où vivent la mémoire et les projets s'était démonté. Les liens symboliques étaient morts et chaque outil le signalait par une erreur trompeuse. Depuis, on vérifie le montage avant de déboguer le logiciel.

## 5. File d'événements : la primitive qui manque

L'article propose une file durable unique : les webhooks, les tâches planifiées et les jobs y écrivent, et un seul worker la lit en regroupant les événements en attente. Il n'y en a pas ici. La boîte mail, les messageries, GitHub et l'agenda sont lus chacun par son propre script, à son propre rythme.

Conséquence : un événement qui tombe entre deux passages, ou qu'aucun mot-clé ne trouve (une note vocale, par exemple), peut rester invisible. Une file unique rendrait tous les événements visibles au même endroit.

## Ce que l'article ne nomme pas : le silence

L'article envisage qu'un crash perde un événement. Ici, l'échec le plus fréquent est un automatisme qui ne fait rien sans le signaler. Un script de notification lancé hors session rendait un code de succès alors que tous ses canaux étaient coupés. Une veille s'arrêtait trop tôt. Une tâche existait sans jamais s'exécuter.

Depuis août 2026, chacun de ces cas porte le mot « silencieux » et entre dans un registre : 148 entrées à ce jour, regroupées en trois motifs :
- on vérifie le lancement et pas l'effet ;
- le contexte implicite n'est jamais testé absent ;
- le silence de « rien à faire » ressemble au silence de « j'ai échoué ».

Tout automatisme passe une seule question : s'il ne fait rien, qu'est-ce qu'on voit ? Si la réponse est « rien », la correction consiste à créer le signal.

---

État au 13 décembre 2026. Texte sous licence CC BY 4.0.
