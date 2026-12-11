# Types de cible : où trouver les capacités et quoi attendre

Identifie le type (une cible en cumule souvent plusieurs : une app desktop avec un chat d'agent IA est à la fois Desktop, Agent IA, API). Pour chaque type : sources de capacités (phase 1), chaîne de vie typique, goulots statistiquement fréquents, vérifications spécifiques.

Sommaire : Agent IA / assistant conversationnel · Backend / API · Application web (front) · Desktop (Tauri/Electron/natif) · Mobile · CLI / bibliothèque / SDK · Pipeline de données / ML · Infra / CI-CD · Base de données · Process non logiciel

---

## Agent IA / assistant conversationnel (chat, outils, MCP, multi-agent)

**Sources de capacités** : catalogue/registre d'outils, schémas d'outils, prompts système et leurs listes de capacités, serveurs MCP, routeur/planificateur/classificateur d'intention, skills/plugins, workflows générés, commandes slash, gabarits, mémoire, UI des cartes/panneaux. Compte les outils déclarés, exposés par défaut, exposés après découverte, réellement appelés (traces/base).
**Chaîne** : message → détection de langue/intention → routage (chemin rapide déterministe ou LLM) → sélection du sous-ensemble d'outils → construction du prompt → appel modèle (streaming) → appel d'outil → exécution → résultat renvoyé au modèle → boucle → réponse finale → rendu → mémoire.
**Goulots fréquents** :
- Atteignabilité : outil complet mais absent du catalogue exposé ; outil « découvert » hors catégorie jamais chargé ; plafond du nombre d'outils présentés au modèle (quelques dizaines sur des centaines) ; deux points d'entrée (API et MCP) qui n'appliquent pas les mêmes alias.
- Contrat : même champ nommé `id` et `xId` dans le même domaine, le modèle donne la bonne valeur sous la mauvaise clé ; remplacement global qui casse des schémas ; paramètres requis non indiqués.
- Boucle : plafond de tours atteint et statut « terminé » ; rattrapage qui écrase le plan ; compression qui casse l'appariement appel/résultat ; boucle d'outils sans critère d'arrêt ou sans assertion d'effet.
- Temps : prompt de dizaines de milliers de jetons qui évince le fournisseur rapide et casse le streaming ; trois délais de flux (établissement/inactivité/absolu) ; raisonnement jeté ou mis en tampon (« je ne vois rien ») ; appels LLM séquentiels qui pourraient être parallèles ; coût = nombre d'appels × taille de sortie.
- Faux succès : outil qui renvoie un succès plausible sans agir ; l'agent annonce avoir fait ce qu'il n'a pas fait (récit inventé) ; sous-agents/multi-agent sans assertion d'effet ; coût déclaré mais non mesuré.
- Sortie : rendu dérivé du texte du modèle au lieu des données d'exécution ; troncature d'un résultat d'outil à N caractères sans poignée pour obtenir la suite ; artefacts jamais rattachés au panneau.
- Garde-fous : confirmations acceptées à ~100 % (garde vide) ou, à l'inverse, bloquantes ; liste blanche de capacités qui exclut des outils légitimes.
- Mémoire : écrite par la télémétrie, lue par personne ; contexte de page décoratif (identifiant absent du prompt, lu par zéro outil).
**Vérifications spécifiques** : rejouer des demandes types dans la matrice demande × capacité attendue ; lire des runs ratés en base (tables de traces) avant de lire le code ; mesurer tokens/appels par type de demande ; vérifier que chaque capacité du prompt existe dans le catalogue et inversement.

## Backend / API / services

**Sources** : routes/contrôleurs, specs OpenAPI, jobs/cron/queues, webhooks, handlers d'événements, RPC, GraphQL. **Chaîne** : requête → auth → validation → logique → base/externe → réponse → événement/effet secondaire.
**Goulots** : validation incohérente entre routes ; pas d'idempotence (retries = doubles effets) ; pool de connexions vs concurrence serverless ; durée max de la plateforme < durée de l'opération ; jobs planifiés jamais branchés en prod ; webhooks sans reprise ; pagination absente ; N+1 ; erreurs 500 génériques ; limites de taux ; CORS/CSP ; transactions indisponibles sur le driver HTTP ; migrations non appliquées ; région compute ≠ région base.
**Vérif.** : appeler réellement les routes (staging/local) avec entrées valides, invalides, volumineuses ; lire les logs 5xx et latences p95 ; lister les jobs et leur dernière exécution.

## Application web (front)

**Sources** : routes/pages, composants interactifs, formulaires, appels réseau, state stores, service workers. **Chaîne** : action UI → état → appel API → rendu du résultat.
**Goulots** : état lu en retard (closure) ; hydratation cassée ; bundle gonflé (gros catalogues, imports morts) ; cache de dev qui ment ; états vide/chargement/erreur absents ; enveloppes d'API non déballées (écran blanc) ; raccourcis globaux qui capturent la saisie ; composant monté/démonté qui perd l'état ; accessibilité ; CSS qui diffère dev/prod ; mobile/petits écrans.
**Vérif.** : build de production, taille des bundles, parcours des scénarios dans un navigateur réel, captures.

## Desktop (Tauri, Electron, natif)

**Sources** : commandes IPC, capacités/permissions des fenêtres, plugins natifs, menus, raccourcis, tray/île/widget, sidecars, auto-update, outils locaux (shell, fichiers, captures, automatisation). **Chaîne** : UI → IPC → hôte natif → OS/outil local → retour.
**Goulots** : permission/capability manquante sur une fenêtre (échec muet, seulement en build) ; fenêtre créée hors du fil principal ; dépendances système absentes chez l'utilisateur (ydotool, AT-SPI, Wayland vs X11, navigateur) ; processus/tue qui ne tue rien ; index qui sert l'ancien contenu ; profil temporaire perdu ; client pointé sur serveur de dev ; chemins/droits ; sidecar non empaqueté ; CSP ; mises à jour/signature ; journal local des échecs absent.
**Vérif.** : lancer le build réel (pas seulement le dev) ; lister commandes IPC déclarées vs enregistrées vs appelées ; matrice permissions × fenêtres ; tester sur chaque OS/serveur d'affichage ciblé.

## Mobile

**Sources** : écrans/navigation, modules natifs, permissions, deep links, notifications, stockage. **Goulots** : paquets non alignés avec la version du SDK ; pairs non déclarées (l'app ne bundle même pas) ; permissions à l'exécution refusées sans repli ; réseau instable/hors ligne ; arrière-plan tué par l'OS ; enveloppes d'API qui blanchissent l'écran ; thème/contrastes ; tailles d'écran ; stores (revue, signatures).
**Vérif.** : bundler/compiler réellement ; vérifier l'alignement des versions ; scénarios hors ligne.

## CLI, bibliothèque, SDK

**Sources** : commandes/sous-commandes/flags, API publique exportée, doc. **Goulots** : flag documenté non implémenté ; codes de sortie ignorés ; message d'erreur absent ; comportement non interactif (CI) différent ; compatibilité de versions de l'exécutable ; export manquant (`index`) ; types faux ; documentation dérivée.
**Vérif.** : exécuter chaque commande avec entrée valide/invalide ; comparer exports vs doc.

## Pipeline de données / ML

**Sources** : étapes/DAG, sources et sinks, modèles, jeux d'évaluation. **Goulots** : étape qui absorbe les erreurs et passe des données vides ; schémas dérivés entre étapes ; reprise partielle non idempotente ; fuite de données entre train/test ; débit limité par l'étape la plus lente (identifier laquelle par mesure) ; coût de recalcul ; dimension/type d'embedding incohérent ; dérive non surveillée ; planificateur non branché.
**Vérif.** : volumétrie par étape (entrée/sortie), temps par étape, ligne en échec ; rejouer une fenêtre.

## Infrastructure, CI/CD

**Sources** : pipelines, scripts de déploiement, IaC, secrets, environnements. **Goulots** : facturation/quotas des runners bloquant tout ; étapes qui `continue-on-error` ; caches périmés ; secrets manquants dans un environnement ; déploiement non reproductible ; absence de retour arrière ; régions ; crons hors-processus ; permissions de jeton ; durée des jobs.
**Vérif.** : historique des runs (taux d'échec, durée, étapes ignorées), diff d'environnements.

## Base de données

**Sources** : schéma réel (introspection), migrations, requêtes applicatives, index. **Goulots** : journal de migrations désynchronisé du schéma réel ; requêtes sans index ; verrous longs ; connexions à froid ; limites de taille ; absence de contraintes ; tables jamais utilisées/écrites (0 ligne) ; types inadaptés.
**Vérif.** : comparer schéma attendu/réel ; requêtes lentes ; comptes par table ; plans d'exécution.

## Process non logiciel (opérations, équipe, flux métier)

La méthode s'applique telle quelle : « capacités » = tâches/services que le process promet ; « chaîne » = étapes, passages de relais, validations, outils ; « bottlenecks » = étape unique et surchargée, attente d'approbation, information perdue au transfert, règle ambiguë, dépendance à une personne, étape sans retour d'information, mesure absente. Preuves = historiques, tickets, délais mesurés, entretiens. Lentilles : réinterprète L04 (capacité), L05 (délais d'attente), L08 (approbations), L10 (rework silencieux), L14 (visibilité), L17 (charge humaine).
