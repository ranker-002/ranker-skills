---
name: deep-audit
description: Audit exhaustif et prouvé de n'importe quel système (app, agent IA / chat, API, desktop, mobile, pipeline, CLI, infra, process) pour trouver tous les goulots d'étranglement (bottlenecks) et défauts qui empêchent une capacité ou une demande utilisateur de s'exécuter correctement, puis livrer un plan de résolution complet. À utiliser dès que l'utilisateur demande un audit, une revue complète, un diagnostic, « trouve les bottlenecks / goulots / blocages / points de défaillance », « pourquoi ça ne marche pas / c'est lent / c'est fragile », « audite les capacités / le chat / les outils / le flux X », « qu'est-ce qui empêche X de marcher », « ne laisse rien au hasard », « audit avant release », ou toute demande d'état des lieux fiable d'un système, même formulée vaguement et sans le mot « audit ». Fonctionne pour tout projet, pilote une équipe de sous-agents (par défaut 5 Haiku high + 2 Sonnet medium + 1 Sonnet high), vérifie chaque constat de façon adverse et prouve la couverture avec une matrice capacités × lentilles.
---

# Deep Audit

Un audit est réussi quand l'utilisateur peut dire : « la question que j'ai posée a reçu une réponse complète, chaque affirmation est prouvée, et je sais exactement quoi corriger, dans quel ordre, et comment vérifier ». Ce skill n'est pas une checklist figée : il fournit une méthode, un vocabulaire de défauts et une machinerie de couverture, que tu **adaptes à la demande précise** de l'utilisateur.

## Ce qu'est un bottleneck ici

Pas seulement une lenteur. Un bottleneck est **tout point de la chaîne « demande → résultat » où le flux est bloqué, rétréci, dévié, falsifié ou ralenti**. Sept modes, à nommer dans chaque constat :

| Mode | Signification | Exemple générique |
|---|---|---|
| **Bloque** | la capacité ne peut pas s'exécuter | outil déclaré mais jamais exposé, permission refusée par défaut |
| **Étrangle** | elle s'exécute, mais plafonnée | cap à 15 éléments sur 500, troncature silencieuse |
| **Dévie** | la demande part vers la mauvaise capacité | routeur qui choisit la mauvaise catégorie, alias divergents |
| **Falsifie** | succès apparent, rien n'a eu lieu | fonction qui renvoie un résultat plausible sans agir (no-op), erreur avalée |
| **Ralentit** | coût en temps/jetons/argent hors budget | timeout mal ordonné, cold start, N appels séquentiels |
| **Fragilise** | marche en démo, casse sous charge/variation | pool saturé, dépendance sans repli, état partagé |
| **Aveugle** | on ne peut pas voir que ça échoue | métrique qui mesure autre chose, logs absents, test qui ne tourne pas |

Les défauts qui **falsifient** et rendent **aveugle** sont les plus dangereux : personne ne les remarque. Remonte-les d'un niveau de gravité.

## Règles de fond

- **Lecture seule sur la cible.** Un audit ne modifie rien (sauf si l'utilisateur demande explicitement la correction : phase 7). Pas de commande destructive, pas de migration, pas d'envoi de message, pas d'appel payant non demandé. Ne recopie aucun secret dans le rapport.
- **Aucun constat sans preuve.** Chaque constat cite `fichier:ligne`, sortie de commande, requête en base, trace ou mesure. Un « il me semble que » n'est pas un constat, c'est une hypothèse à vérifier ou à classer `PLAUSIBLE`.
- **Mesurer avant de lire quand c'est possible.** Si logs, traces, base de données, télémétrie ou tests exécutables sont accessibles, ils disent le vrai ; le code dit l'intention. Lance les tests/typecheck/lint existants : une porte de qualité rouge ou des suites qui ne démarrent pas sont déjà des constats.
- **Exhaustivité par mécanisme, pas par échantillon.** Un défaut dans un mécanisme partagé touche toutes ses instances. Audite le mécanisme, puis énumère les instances par balayage scripté (grep/AST/liste), pas par échantillonnage à l'œil. Si tu dois échantillonner, écris-le dans la matrice.
- **Respecte les conventions du projet** : lis `CLAUDE.md` / `AGENTS.md` / README pour savoir où ranger le rapport, quelle langue, quelles interdictions, quelle mémoire à mettre à jour.
- Réponds dans la langue de l'utilisateur ; le rapport suit la même langue.

## Workflow

```
0 Contrat → 1 Cartographie → 2 Matrice → 3 Dispatch → 4 Vérification adverse → 5 Clôture couverture → 6 Rapport + plan → 7 Correction (si demandée)
```

Crée dès la phase 0 un dossier de travail (`<scratchpad>/audit-<slug>/` ou, à défaut, `.audit/<slug>/`) contenant `ledger.json`. Le script `scripts/ledger.py` (stdlib seule) tient le registre : matrice de couverture, constats, vérifications, contrôle de complétude. Voir « Registre » plus bas.

### Phase 0 : Contrat d'audit

Transforme la demande en contrat écrit (5-10 lignes, dans le ledger et en tête du rapport). Déduis tout ce que tu peux de la demande et du contexte ; ne pose **qu'une** question, et seulement si une mauvaise réponse ferait auditer la mauvaise chose.

- **Objet** : quel système, quelle version/branche, quel environnement (dev, prod, les deux ; l'écart entre les deux est lui-même un terrain à bottlenecks).
- **Question** : ce que l'utilisateur veut savoir ou garantir, dans ses mots. « Tout ce qu'il est capable de faire » = audit de capacités ; « pourquoi c'est lent » = audit de latence ; « avant release » = audit de portes et de régressions.
- **Périmètre** : dedans / dehors. Par défaut, toute la chaîne de bout en bout, y compris ce qui est à la frontière (plateforme d'hébergement, fournisseurs externes, OS).
- **Axe** : par défaut « tout ce qui peut empêcher l'exécution correcte d'une capacité ou d'une demande ». Un axe plus étroit (sécurité, coût, latence) pondère les lentilles mais ne supprime jamais les autres : un goulot hors axe qui bloque la capacité reste un constat.
- **Profondeur** : exhaustive par défaut. L'utilisateur qui dit « ne laisse rien au hasard » l'a déjà dit : cela impose la matrice de couverture complète (phase 5).
- **Moyens de preuve disponibles** : code seul, exécution locale, base de données, logs/traces prod, tests. Note ce qui manque : ce sera dans « non vérifié ».
- **Livrable** : rapport + plan de résolution ordonné + registre. Plus la correction si demandée.

Adapte la forme à la demande. Ex. : « pourquoi X ne marche pas » → trace d'un seul chemin en différentiel (marche vs ne marche pas) avant tout balayage. « Audit des capacités du chat » → l'inventaire des capacités est le cœur. « C'est lent » → décomposition du budget de latence, mesures d'abord. Lis `references/target-types.md` pour le type de cible rencontré.

### Phase 1 : Cartographie (le dénominateur de l'audit)

Établis la liste de **ce que le système prétend faire**, par trois sources, et compare-les :

1. **Déclaré** : docs, README, prompts système, catalogues d'outils/routes/commandes, menus d'UI, specs d'API, flags, marketing.
2. **Implémenté** : points d'entrée, handlers, registres, exports effectifs.
3. **Exercé** : tests, logs, traces, lignes en base, usage réel.

L'écart entre ces trois ensembles est une classe de constats à part entière : déclaré mais non atteignable, implémenté mais non déclaré (invisible pour l'utilisateur et le routeur), jamais exercé (non prouvé). Numérote chaque capacité `C01…` (nom, point d'entrée, famille). Si l'inventaire dépasse ~60 éléments, la matrice travaille par **famille** (`F-…`), mais chaque famille garde son effectif compté et ses instances énumérées par balayage dans le ledger.

Définis ensuite 5 à 12 **scénarios de bout en bout** réalistes : les parcours les plus fréquents, les plus critiques, et des cas adverses (demande ambiguë, très longue, simultanée, hors ligne, dépendance dégradée, premier lancement/démarrage à froid, permission refusée, échec partiel, mauvaise langue, entrée volumineuse). Ils servent à tracer la chaîne complète : les goulots d'interaction n'apparaissent que là.

### Phase 2 : Matrice capacités × lentilles

Chaque capacité traverse une **chaîne de vie** ; un bottleneck est un maillon qui casse :

`Intention → Routage/sélection → Exposition (atteignabilité) → Autorisation/garde-fous → Contrat d'entrée → Exécution (dépendances, ressources, temps) → Contrat de sortie → Présentation/retour → Persistance/état → Reprise/observabilité`

Les **lentilles** (L01…L17 dans `references/bottleneck-taxonomy.md`) sont les questions systématiques posées à chaque maillon : atteignabilité, routage, contrats, plafonds/troncatures, temps/timeouts, concurrence/ressources, état/contexte, garde-fous, dépendances, erreurs/faux succès, présentation, données, config/env, observabilité, portes de qualité, coût/échelle, flux humain. **Lis ce fichier en entier avant de dispatcher** : il contient, pour chaque lentille, les questions, les sondes (motifs de recherche agnostiques du langage) et les symptômes typiques.

La taxonomie est un menu, pas un mandat. Ajoute des lentilles sur mesure quand la demande l'exige (accessibilité, conformité, i18n, énergie…) : `ledger.py init` accepte des lentilles personnalisées. Marque une lentille `na` seulement avec une raison écrite.

Cherche explicitement les **interactions** : deux limites chacune correcte mais incompatibles (timeout amont plus court qu'aval, plafond d'outils < nombre d'outils exposés, retries × concurrence qui saturent un pool, compression de contexte qui casse l'appariement appel/résultat).

### Phase 3 : Dispatch des sous-agents

L'équipe par défaut (préférence permanente du propriétaire du skill ; un ordre contraire de l'utilisateur prime) : **8 agents lancés en parallèle dans un seul tour**.

| Rôle | Modèle / effort | Nature du travail |
|---|---|---|
| 5 × Balayeur | Haiku, `effort: high` | zones larges, mécaniques, énumérables : inventaire, plafonds/timeouts/limites, config/env, erreurs et faux succès, tests/portes |
| 2 × Analyste | Sonnet, `effort: medium` | zones de complexité moyenne : routage/contrats/schémas, état/concurrence/dépendances |
| 1 × Traceur senior | Sonnet, `effort: high` | le plus dur : traces de bout en bout des scénarios critiques, interactions entre limites, puis vérification adverse en phase 4 |

L'attribution suit la **complexité du raisonnement**, pas la taille des fichiers : Haiku excelle à énumérer et comparer des listes avec un format de sortie strict ; il est faible pour déduire une panne distribuée sur 5 fichiers. Donne donc aux Haiku des tâches fermées (« liste toutes les occurrences de X avec leur valeur et l'endroit où elles sont lues »), aux Sonnet les raisonnements causaux. Le détail du découpage, les gabarits de brief et le format de sortie JSON sont dans `references/agent-roster.md` : **lis-le avant de lancer**.

Règles de dispatch :
- Passe `model` (`haiku` / `sonnet`) et `effort` (`high` / `medium`) à l'outil de sous-agents ; ils sont ici demandés explicitement par la préférence de l'utilisateur. Cet outil change de nom et d'options selon le harnais (`Agent` dans Claude Code, `subagent` avec un nom d'agent dans OpenCode, `spawn_agent` dans Codex) : cherche-le avec `search` si besoin, traduis `model`/`effort` dans ce que le harnais accepte, et si aucune option d'effort n'existe, compense par la taille de la tâche (plus étroite = plus fiable). Lance en arrière-plan, tous dans le même tour, puis attends les notifications (pas de polling).
- Chaque brief est autonome : l'agent ne voit pas ta conversation. Donne-lui le contrat, sa zone, ses lentilles, les règles de preuve, le format de sortie, l'interdiction d'écrire dans la cible.
- Les rapports d'agents ne sont pas visibles de l'utilisateur : c'est toi qui synthétises. Fusionne-les dans le ledger (`ledger.py merge`).
- Un agent qui rend un résultat mince, sans cellule `not-checked` honnête ni preuve, est relancé en plus étroit (zone réduite, tâche plus fermée), pas accepté.
- Sans accès aux sous-agents, ou si l'utilisateur impose une autre équipe, exécute les mêmes passes toi-même, séquentiellement, avec la même discipline de ledger. Cible minuscule : réduis le nombre d'agents, jamais le nombre de lentilles.

### Phase 4 : Vérification adverse

Les audits produisent des faux positifs (garde déjà présente en amont, code mort, chemin réservé aux tests, flag désactivé en prod, version déjà corrigée). Un constat faux coûte la confiance de l'utilisateur.

1. **Dédoublonne et regroupe par cause racine** : 40 symptômes sont souvent 5 causes. Un constat = une cause, N symptômes.
2. **Réfutation** : pour chaque constat P0/P1 et tout constat de niveau de preuve ≤ E2, un agent *différent* de celui qui l'a trouvé (le Traceur senior, ou toi) tente de le réfuter : relit le code cité, cherche la garde ou le repli qui l'annule, vérifie que le chemin est vivant (appelé en prod, branche courante), reproduit si possible. Verdict : `CONFIRMED` / `REFUTED` / `PLAUSIBLE` (nécessite une exécution que tu ne peux pas faire ; dis laquelle).
3. Les constats réfutés restent listés (une ligne chacun) : ils évitent de les ressortir au prochain audit.

Niveaux de preuve : **E4** reproduit/mesuré (exécution, base, trace) · **E3** tracé statiquement de bout en bout avec `fichier:ligne` à chaque maillon · **E2** lecture d'un seul site · **E1** inférence par motif. Un P0 exige E3 ou E4 et `CONFIRMED`.

### Phase 5 : Clôture de couverture

C'est ce qui rend « rien au hasard » vérifiable. Lance `python <skill>/scripts/ledger.py check ledger.json`. Il échoue tant que :
- une cellule capacité × lentille est vide (`unchecked`) ;
- une cellule `na` ou `not-checked` n'a pas de raison écrite ;
- un constat n'a pas de preuve, de cause racine, de correctif ou de critère de validation ;
- un P0/P1 n'est pas `CONFIRMED`/`PLAUSIBLE` avec vérificateur nommé ;
- une cellule renvoie à un constat inexistant.

Puis passe une **revue du trou** : quelles capacités n'apparaissent dans aucun constat et aucune cellule `ok` argumentée ? Quel module n'a été ouvert par aucun agent ? Quelle classe de la taxonomie n'a pas été appliquée ? Les interactions ont-elles été cherchées ? Chaque trou trouvé repart en phase 3 sur une zone étroite. Boucle jusqu'à `check` vert. Ce qui reste réellement invérifiable (pas de prod, pas de clé) est déclaré dans « Non vérifié », avec ce qu'il faudrait pour le vérifier : on ne cache jamais un trou.

### Phase 6 : Rapport et plan de résolution

Utilise `references/report-template.md` (structure imposée). Le plan doit couvrir **100 % des constats confirmés** : chacun a un correctif concret (le plus petit changement suffisant, où le faire), un critère de validation (test, mesure, commande) et un effort (S/M/L). Les correctifs sont ordonnés en **lots** selon les dépendances (ce qui débloque le reste d'abord, puis gains rapides, puis durcissement). Fournis aussi un ordre de re-test : les cellules de la matrice à rejouer après chaque lot.

Gravité (écris la règle appliquée dans le rapport) :
- **P0** : bloque ou falsifie une capacité centrale pour la plupart des cas d'usage ; ou perte de données ; ou faille exploitable.
- **P1** : bloque ou dégrade nettement une capacité significative dans des conditions courantes.
- **P2** : conditions particulières, contournement existant, ou dégradation modérée.
- **P3** : latent, hygiène, durcissement.
Remonte d'un niveau tout défaut silencieux (mode Falsifie/Aveugle).

Écris le rapport dans le lieu conventionnel du projet (dossier de docs/notes/mémoire indiqué par `CLAUDE.md`/`AGENTS.md`) ou, à défaut, `audit-<slug>-<AAAA-MM-JJ>.md` à la racine de travail, avec `ledger.json` à côté. Dans le chat : verdict en 3-6 lignes, top des goulots, lien du rapport, ce que l'utilisateur doit décider ou faire. Publie en artefact seulement si l'utilisateur veut le partager.

### Phase 7 : Correction (seulement si demandée)

« Audit et corrige » ou « applique le plan » active cette phase. Travaille par lot, branche dédiée selon les règles git du projet, un test qui échoue avant/passe après par constat, puis rejoue les cellules de matrice concernées et mets le ledger à jour (`ledger.py resolve F012 --note …`). Ne déclare un constat résolu qu'avec la preuve du critère de validation. Les actions sensibles ou irréversibles (migration prod, suppression, paiement, envoi) restent soumises à l'accord de l'utilisateur.

## Registre (`scripts/ledger.py`)

```bash
L=<chemin du skill>/scripts/ledger.py
python $L init ledger.json --contract "Objet…; Question…" \
   --caps "C01:Créer une tâche:tâches,C02:Recherche web:recherche" \
   [--lenses default | L01,L04,… ] [--extra-lens "X1:Accessibilité"]
python $L merge ledger.json agent1.json agent2.json     # fusionne les sorties d'agents
python $L set-cell ledger.json C01 L05 ok --note "timeout 30s lu à api.ts:41, cohérent avec la plateforme"
python $L verify ledger.json F003 CONFIRMED --by "traceur-senior" --note "reproduit, voir logs"
python $L status ledger.json        # avancement de la couverture
python $L check ledger.json         # porte de complétude (code retour ≠ 0 si trou)
python $L report ledger.json        # matrice + constats triés en Markdown
```

Les sorties d'agents suivent le format JSON de `references/agent-roster.md` ; `merge` renumérote les constats pour éviter les collisions et réécrit les renvois des cellules. Une cellule joker (`"cap": "*"`) est permise pour un balayage global, à condition d'une note qui dit ce qui a été balayé et comment.

## Fichiers de référence

- `references/bottleneck-taxonomy.md` : les 17 lentilles, sondes et symptômes. **À lire avant la phase 2.**
- `references/target-types.md` : où trouver les capacités et quels goulots attendre selon le type de cible (agent IA/chat, API, front, desktop, mobile, CLI/SDK, pipeline, infra/CI, base de données, process non-code).
- `references/agent-roster.md` : découpage de l'équipe, gabarits de brief, format de sortie. **À lire avant la phase 3.**
- `references/report-template.md` : structure du rapport et fiche de constat.

## Pièges fréquents de l'audit lui-même

- S'arrêter à dix constats parce que la liste « fait complète » : la matrice, pas la fatigue, décide de la fin.
- Auditer ce que le code dit faire au lieu de ce qui arrive : cherche toujours une trace d'exécution réelle.
- Croire un test vert : vérifie qu'il tourne réellement (suites silencieusement ignorées, mocks qui masquent le vrai chemin, couverture lissée par les petits fichiers).
- Proposer un correctif générique (« ajouter des retries ») : donne l'endroit, la valeur, le test.
- Rapport qui n'agit pas sur la demande : relis le contrat de la phase 0 avant de rendre ; chaque point de la question doit avoir sa réponse explicite.
