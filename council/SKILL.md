---
name: council
description: "Boucle council : améliorer une fonctionnalité par rounds notés /10 par un conseil LLM indépendant jusqu'à la note cible (10/10 par défaut). À utiliser dès que l'utilisateur demande un council/conseil, une boucle notée, « améliore jusqu'à X/10 », « lance le council », ou veut itérer avec évaluation externe à chaque amélioration — même sans le mot council, si la demande est d'améliorer itérativement jusqu'à un score mesuré."
compatibility: "Nécessite un moyen de déléguer à un modèle configurable en thread séparé à chaque round (sous-agent/delegate_task avec modèle+variant choisis), git, et la capacité d'exécuter un banc réel de la fonctionnalité."
---

# Council — améliorer par rounds notés jusqu'à la cible

Une boucle fermée : **mesurer → améliorer → commit → conseil note → répéter**, jusqu'à la note cible ou jusqu'au plafond prouvé. Le conseil est un LLM séparé, en thread neuf à chaque round, qui juge les résultats réels (banc), jamais les intentions du code.

## 0. Invocation — les trois questions avant tout code

1. **La cible** : note demandée par l'utilisateur ; à défaut, **10/10**.
2. **Le modèle du conseil** : s'il n'est pas nommé dans la demande, **poser la question en premier** (avant tout setup) : proposer le modèle par défaut de l'environnement (souvent le modèle gratuit puissant disponible, variant haut) + les alternatives réellement disponibles (via les capacités de délégation). Le modèle choisi vaut pour **tous** les rounds. Résoudre son **ID exact** (provider/modèle/variant) dans les capacités et le noter au ledger — « Spark xhigh » ne suffit pas, l'ID résolu si. L'utilisateur peut interrompre à tout moment pour en changer : accuser réception, noter le changement dans le ledger, l'appliquer au round suivant.
3. **La fonctionnalité** : une phrase — quoi, pour qui, quel comportement « fini » ressemble.

Si la demande ne contient ni mot council ni boucle notée, ne pas démarrer cette boucle : c'est une tâche d'amélioration ordinaire.

## 1. Round 0 — banc, grille, baseline (avant tout code de la fonctionnalité)

1. **Branche propre** : worktree/branche dédiée depuis `origin/main` frais (fetch d'abord). Jamais le checkout sale ou une branche feature existante. Un commit par round sur cette branche.
2. **Grille de notation figée** : 3 à 6 critères sur mesure pour la fonctionnalité (ex. pertinence, couverture, exploitabilité, fiabilité, honnêteté pour une recherche ; correctitude, robustesse, performance, qualité perçue pour un outil), chacun /10 + note globale /10. Écrite une fois, **jamais modifiée ensuite** — sinon les notes ne sont plus comparables.
3. **Banc réel obligatoire** : un moyen d'exercer la fonctionnalité par ses vrais points d'entrée (pas de mocks de la chose mesurée) sur des cas représentatifs de l'usage réel, avec sorties sauvegardées par round : `baseline`, `r1`, `r2`… dans des fichiers datés/non écrasés (souvent `/tmp/opencode/` pour les bancs réseau, un script/test versionné sinon). Le banc précède tout code : **pas de banc mesurable = escalader, pas démarrer**.
   - Disclose les limites d'environnement dans le banc (IP rate-limitée, quotas, premier appel froid) : le conseil doit pouvoir séparer bruit et structurel.
   - Une requête de chauffe en tête si le premier appel du process est pénalisé (DNS froid, JIT) — étiquetée comme telle, exclue de la note.
4. **Baseline mesurée** avant la première amélioration. Le ledger commence ici.

## 2. Boucle par round

1. **Lire le verdict précédent** (ou la baseline au round 1) : prendre ses écarts priorisés dans l'ordre. Classer chaque échec **système vs modèle** depuis les traces/sorties — corriger le système dans le code ; transformer les fautes de modèle en gardes (refus + relance dans le résultat d'outil, vérification d'effet, assertion), jamais en prompt plus long.
2. **Implémenter** le plus petit changement complet qui adresse les écarts du haut de la liste (code + tests des règles nouvelles).
3. **Tester** : suites ciblées vertes, typecheck, lint sur les fichiers touchés.
4. **Re-mesurer** : relancer le banc → nouveau fichier `r<N>` (jamais écraser les précédents).
5. **Committer** le round (message : ce qui change + pourquoi, pas la note — elle arrive après).
6. **Lancer le conseil** : nouveau thread/sous-agent, modèle+variant choisis à l'invocation, brief autoportant (template §4). Le conseil ne modifie rien.
7. **Reporter la note à l'utilisateur** en une ligne par round (note, delta, écart n°1).

## 3. Règles d'arrêt

- **Cible atteinte** (note globale ≥ cible) → finir (§5).
- **Plateau** : 2 rounds consécutifs sans gain de note globale **et** le conseil attribue le plafond à un mur externe (secret manquant, quota, réseau/IP, fournisseur) → **escalader** : arrêter la boucle, documenter le plafond et l'action exacte qui débloque au seul utilisateur (ex. « créer une clé API gratuite X et la poser dans .env »), livrer quand même (§5). Ne jamais tourner à vide en bouclant sur un mur externe.
- **Modèle changé par l'utilisateur** en cours de boucle : appliquer dès le round suivant, noter dans le ledger. Ce n'est pas un redémarrage.
- Un round qui régresse se corrige au round suivant ; une régression de label honnête (ex. `strong`→`weak` justifié) n'est pas une régression de code — le dire explicitement.

## 4. Brief du conseil (template, à remplir par round)

> Tu es le CONSEIL d'évaluation, ROUND <N> (nouveau thread), de la fonctionnalité <X> de <projet>. Aucune modification de code. Note /10, preuves, sceptique.
>
> HISTORIQUE : <trajectoire des notes + commits par round, 1 ligne chacun>. Grille figée (round 0) : <critères>. Ce round a implémenté : <résumé du commit>. (Round >1 : ses écarts prioritaires étaient <liste>.)
>
> BANCS : baseline <fichier>, round précédent <fichier>, round actuel <fichier> (warmup éventuel exclu). Code : <chemin/branche>. Contexte environnement à distinguer du structurel : <limites connues>.
>
> MÉTHODE : bancs + code uniquement. Ne relance pas de banc en rafale si la ressource mesurée est rate-limtable ; au plus une passe via <moyen de mesure> si un chiffre manque.
>
> CRITÈRES par cas : <grille figée>. Pour chaque critère, dis si le signal mesuré peut être trompé (ex. un max qui blanchit un lot, un titre qui contient le mot sans répondre) — le conseil note le livré, pas le meilleur candidat.
>
> RENDU (français si l'utilisateur parle français) :
> - NOTE GLOBALE X/10 (historique : …)
> - Notes par cas du banc actuel + preuves citées (lignes)
> - Chaque écart du round précédent : résolu / partiel / présent / régression introduite
> - ÉCARTS RESTANTS priorisés vers la cible (cause code précise + correctif ; code vs environnement vs secret)
> - VERDICT : gain réel vs round précédent ? Le plafond sans secret est-il atteint ? Quel est le secret/action minimum qui débloquerait la suite, échelon par échelon dans le code concerné ?

## 5. Livraison

- Un commit par round ; **PR finale vers la branche par défaut, jamais mergée sans feu vert explicite** de l'utilisateur. Le corps de PR contient : trajectoire des notes par round, preuves banc par banc (2-3 lignes), plafond atteint le cas échéant + l'action requise de l'utilisateur, risques/rollback.
- Nettoyage : supprimer les bancs temporaires non versionnés (tests jetables), garder les sorties de banc hors dépôt ou dans le ledger si le projet les conserve.
- Si le projet a une mémoire durable (Brain, learnings…), y consigner : notes par round, plafond, secret/action en attente — en une leçon par fichier, pas un rapport.

## 6. Pièges de la boucle (appris en conditions réelles)

- **Même thread = conseil complaisant.** Nouveau thread à chaque round, sans l'historique : il ne peut pas être influencé par les justifications du round précédent, seulement par les bancs et le code.
- **Noter le code, pas le livré.** Le conseil doit juger les sorties du banc (résultats réels), preuve par preuve. Un correctif « présent en code » sans effet au banc = partiel, pas résolu.
- **Banc bruité = notes bruitées.** Rate-limits IP, quotas, DNS froid et premier-appel-à-froid dominent les micro-diffs : exiger du conseil la séparation bruit/structurel, et ne jamais conclure une régression de code sur un seul échantillon non instrumenté.
- **Labels auto-décernés par le système mesuré.** Si la fonctionnalité produit son propre indicateur de qualité, le conseil doit le challenger (est-il saturable par du bruit bien formé ?). Un label honnête qui dégrade la note est un gain, pas une régression.
- **Le juge a besoin de budget.** Si la fonctionnalité a un étage de jugement/reclassement, réserver son temps dans le budget total — sinon il ne tourne jamais et tout repose sur des proxys lexicaux.
- **Ne pas confondre plafond code et plafond environnement.** Quand le conseil dit « sans secret X, plafond ~N », la boucle s'arrête (§3) : la suite est une action utilisateur, pas un round de plus.
- **Le banc se rejoue, il ne se réécrit pas.** Mêmes cas, même protocole d'un round à l'autre ; enrichir le banc (scores, dates, plus de candidats affichés) seulement en l'annonçant, jamais en changeant les cas en cours de route pour faire monter la note.
