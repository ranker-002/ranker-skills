# Taxonomie des bottlenecks : 17 lentilles

Chaque lentille est une question posée **à chaque capacité et à chaque maillon de la chaîne**. Pour chacune : la question, ce qu'on cherche, les sondes (motifs à chercher quel que soit le langage, à adapter à la syntaxe), et les symptômes qu'un utilisateur ou un journal montre.

Sommaire : L01 Atteignabilité · L02 Routage · L03 Contrats · L04 Plafonds & troncatures · L05 Temps · L06 Concurrence & ressources · L07 État & contexte · L08 Garde-fous & permissions · L09 Dépendances · L10 Erreurs & faux succès · L11 Présentation · L12 Données · L13 Config & environnements · L14 Observabilité · L15 Portes de qualité · L16 Coût & échelle · L17 Flux humain

Familles de défauts les plus récurrentes dans les audits réels, à chercher en priorité : faux succès (no-op), capacité déclarée mais inatteignable, plafond qui ne plafonne rien ou, à l'inverse, qui coupe en silence, plusieurs délais superposés dont un seul a été relevé, même champ nommé de deux façons, tests/portes qui ne tournent pas ou sont rouges depuis longtemps, « marche en dev, pas en prod », métrique qui mesure autre chose que ce qu'on croit.

---

## L01 Atteignabilité : déclaré ≠ exposé

**Question** : pour chaque capacité, existe-t-il un chemin réel et complet de l'utilisateur jusqu'à l'exécution ?
**Cherche** : capacité implémentée mais jamais enregistrée ; enregistrée mais filtrée (liste blanche, catégorie, rôle, plateforme, flag) ; exposée mais jamais proposée par le routeur/UI ; documentée mais supprimée ; code mort ; deux registres qui divergent ; chargement paresseux qui ne se déclenche jamais ; chaîne planificateur → catégorie → catalogue coupée à un maillon.
**Sondes** : liste des identifiants dans le registre vs dans la doc vs dans l'UI (diff d'ensembles) ; recherche des appelants de chaque handler (zéro appelant = mort) ; `enabled|disabled|flag|feature|beta|allowlist|whitelist|hidden|deprecated` ; points d'entrée multiples (HTTP, CLI, MCP, queue, cron) qui n'appliquent pas tous les mêmes alias/gardes.
**Symptômes** : « il sait faire X dans la doc mais ne le fait jamais », capacité à 0 invocation en production.

## L02 Routage et sélection

**Question** : une demande réelle aboutit-elle à la bonne capacité, de façon stable ?
**Cherche** : ambiguïté entre capacités voisines ; noms ou descriptions trop proches ; classificateur d'intention aux catégories incomplètes ; langue non couverte ; capacité hors catégorie jamais chargée ; limite du nombre de candidats présentés au modèle/routeur ; alias définis en deux endroits qui divergent ; routeur déterministe masquant le LLM (ou l'inverse) ; mauvais repli par défaut.
**Sondes** : tables d'alias/synonymes/regex ; `fallback|default|else|catch-all` dans le routeur ; nombre de capacités présentées vs nombre disponibles ; jeu de requêtes d'essai × capacité attendue (matrice de confusion si exécutable) ; prompts/instructions qui nomment des capacités inexistantes.
**Symptômes** : mauvaise action pour une demande claire ; « supprimer » qui liste ; résultats différents selon la formulation.

## L03 Contrats et schémas

**Question** : producteur et consommateur parlent-ils exactement la même forme ?
**Cherche** : champ nommé différemment selon le domaine (`id` / `taskId`) ; types qui ne coïncident pas (nombre vs chaîne, date) ; paramètres requis non déclarés ; validation trop stricte (rejette l'entrée légitime) ou trop lâche (laisse passer, échoue plus loin) ; coercition silencieuse ; version de schéma en dérive entre client, serveur, base, doc ; définitions dupliquées ; remplacements globaux de masse qui ont cassé des schémas ; enveloppes de réponse que le client ne déballe pas.
**Sondes** : toutes les définitions d'un même concept (grep du nom) ; schéma de validation vs type TypeScript/Python vs table ; `as any|cast|unwrap|!|unsafe|ignore|passthrough|additionalProperties|optional`; contrat des erreurs.
**Symptômes** : 400/422 sur des appels « corrects », écran blanc sur enveloppe inattendue, ID valide donné sous la mauvaise clé.

## L04 Plafonds, limites et troncatures

**Question** : quelles quantités sont bornées, par qui, et que se passe-t-il au bord ?
**Cherche** : max jetons/caractères/éléments/pages/étapes/tours/profondeur/taille de fichier/lignes ; plafond qui ne retient rien (compté mais jamais appliqué) ; plafond appliqué sans signal (troncature silencieuse, « 2 000 car. sans poignée pour récupérer la suite ») ; plafonds incompatibles entre couches (UI 50, API 20, base 100) ; limite d'outils exposés inférieure à l'ensemble utile ; boucle arrêtée au plafond mais notée « terminée ».
**Sondes** : `max|limit|cap|top_k|take|slice|head|truncate|ellipsis|\.\.\.|page_size|batch|chunk|MAX_|_LIMIT|budget|quota|depth|steps|turns|iterations` ; comparer chaque valeur à la taille réelle des données et à la valeur de la couche voisine ; vérifier où chaque valeur est **lue** (une constante jamais lue ne plafonne rien).
**Symptômes** : résultats incomplets sans avertissement, « terminé » alors que seule une partie a été traitée, tâche longue coupée au même point.

## L05 Temps : latence, timeouts, retries

**Question** : le temps total tient-il dans chaque budget, et les délais sont-ils ordonnés ?
**Cherche** : un flux a souvent **plusieurs** délais (établissement de connexion, inactivité entre morceaux, durée absolue) : n'en relever qu'un ne sert à rien ; durée maximale imposée par la plateforme d'hébergement vs durée réelle de l'opération ; délai amont plus court que l'aval (le client abandonne avant que le serveur finisse) ; démarrage à froid ; appels séquentiels qui pourraient être parallèles ; retries sans backoff/jitter qui amplifient la panne ; keepalive absent sur flux longs ; polling trop fréquent ou trop rare ; prompt énorme qui change de fournisseur ou casse le streaming ; temps mesuré hors du chemin réel.
**Sondes** : `timeout|deadline|maxDuration|keepalive|heartbeat|retry|backoff|sleep|poll|interval|ttl|abort|signal|cold|warm`; établir un budget : somme des étapes en série vs plafond le plus bas de la chaîne ; traces/horodatages réels si accessibles (percentiles, pas moyennes).
**Symptômes** : coupures intermittentes à durée constante, « ça marche en local », premier appel lent, la 2ᵉ requête réussit.

## L06 Concurrence et ressources

**Question** : que se passe-t-il quand plusieurs choses arrivent en même temps ou que les ressources sont rares ?
**Cherche** : pool de connexions saturé (le message d'erreur accuse souvent la base alors que le pool local est plein) ; connexion à froid lente ; verrous, files, sémaphores sans limite ni délai ; boucle d'événements bloquée par du synchrone ; fuite de descripteurs/mémoire/processus ; course entre écritures ; pas de contre-pression (producteur plus rapide que consommateur) ; limites de taux des fournisseurs ; réentrance (même action lancée deux fois) ; double-clic/rafale ; tâches de fond sans propriétaire.
**Sondes** : `pool|max_connections|semaphore|mutex|lock|queue|worker|thread|spawn|async|await|Promise.all|rate|throttle|debounce|singleton|global state|setInterval`; relation (retries × concurrence) vs taille de pool ; pas d'idempotence = doubles effets.
**Symptômes** : erreurs de connexion sous charge, blocage total puis reprise, effets doublés, mémoire qui monte.

## L07 État, contexte et mémoire

**Question** : l'information nécessaire est-elle encore là, cohérente et dans le bon ordre quand on en a besoin ?
**Cherche** : fenêtre de contexte qui grossit jusqu'à débordement ; compression/résumé qui casse l'appariement appel↔résultat d'outil ou perd l'objectif ; état en mémoire perdu au redémarrage/déploiement/instance serverless différente ; cache périmé ; état en retard sur l'UI (lecture d'un état obsolète dans une closure) ; reprise après coupure impossible ; session mélangée entre utilisateurs/projets ; mémoire écrite mais jamais relue (télémétrie déguisée en mémoire) ; plan écrasé par un rattrapage ; idempotence.
**Sondes** : `cache|memo|session|store|state|ref|global|singleton|localStorage|redis|ttl|invalidate|compact|summarize|truncate history|resume|checkpoint`; pour chaque donnée « mémorisée » : qui l'écrit, qui la lit (zéro lecteur = décorative).
**Symptômes** : l'assistant « oublie », ancien texte servi, comportement différent après un rafraîchissement/redéploiement.

## L08 Garde-fous, permissions, autorisations

**Question** : les gardes laissent-elles passer l'usage légitime et arrêtent-elles l'illégitime, et à quel prix pour l'utilisateur ?
**Cherche** : permission/scope/capability manquante qui bloque en silence (très fréquent sur apps à capacités : desktop, mobile, extensions) ; refus par défaut sans message ; confirmations si fréquentes qu'elles sont acceptées à 99 % (fatigue d'approbation = garde vide) ; garde appliquée sur un point d'entrée mais pas sur un autre ; liste blanche trop étroite ; sandbox qui interdit le chemin nécessaire ; jetons expirés sans renouvellement ; différence de droits dev/prod ; contrôles d'accès absents (aussi un risque de sécurité : signale-le).
**Sondes** : `permission|scope|capability|allow|deny|guard|policy|confirm|approve|sandbox|role|acl|csp|cors|origin|token|expires|refresh`; comparer l'ensemble des actions permises à l'ensemble nécessaire à chaque capacité ; taux de confirmations acceptées/refusées si journalisé.
**Symptômes** : « rien ne se passe » au clic, refus muet, fenêtre ou ressource inaccessible seulement en build.

## L09 Dépendances et intégrations

**Question** : que se passe-t-il quand ce dont on dépend est lent, absent, changé ou refuse ?
**Cherche** : fournisseur unique sans repli ; repli qui masque la panne ; version/modèle/API retirée ou changée ; quota/crédit épuisé ; clé manquante en prod ; réseau/proxy/pare-feu ; dépendance locale (binaire, service, driver, OS, Wayland vs X11, navigateur) absente chez l'utilisateur final ; transport qui ne marche qu'en local (adresse locale appelée depuis une fonction distante) ; fournisseurs « gratuits » qui ont disparu ; liste de modèles/fournisseurs périmée ; paquets non alignés (pairs non déclarées, versions du SDK désalignées).
**Sondes** : toutes les URL/hôtes/endpoints en dur ; `localhost|127.0.0.1|0.0.0.0`; liste des dépendances externes et pour chacune : repli ? délai ? erreur remontée ? ; `package.json`/`pyproject`/`Cargo.toml` : pairs, versions flottantes, paquets dupliqués ; contrôle de santé.
**Symptômes** : marche chez le développeur uniquement, panne soudaine sans changement de code, erreurs 401/403/429/5xx.

## L10 Erreurs, reprise et faux succès

**Question** : quand quelque chose échoue, le système le sait-il, le dit-il, et sait-il reprendre ?
**Cherche** : **no-op silencieux** (la fonction renvoie un résultat plausible sans rien faire : valeur par défaut, liste vide, `ok: true` constant, chemin « non implémenté » qui retourne succès) ; exceptions avalées (`catch {}`, `except: pass`, `.catch(() => {})`) ; échec partiel noté succès ; statut « terminé » sur plafond atteint ; repli qui écrase la réponse du modèle/de l'étape précédente ; effets de bord faits à moitié sans annulation ; erreurs non typées (tout devient « erreur inconnue ») ; codes de sortie ignorés ; assertion d'effet absente (on ne vérifie pas que l'action a réellement eu lieu) ; boucles de retry sur erreurs non rattrapables, et à l'inverse la seule erreur rattrapable non rattrapée.
**Sondes** : `catch|except|rescue|recover|unwrap_or|\|\| \[\]|\?\? \{\}|return true|ok: true|success: true|TODO|FIXME|not implemented|stub|noop|mock|fallback|ignore|swallow|exit code|\.status`; pour chaque fonction à effet de bord : où est la preuve que l'effet a eu lieu ? Test d'écriture : appeler avec une entrée invalide, regarder si l'échec est visible.
**Symptômes** : l'assistant annonce avoir fait ce qui n'a pas été fait ; zéro erreur dans les logs alors que l'utilisateur voit l'échec.

## L11 Sortie et présentation

**Question** : le résultat obtenu arrive-t-il, lisible et fidèle, devant l'utilisateur ?
**Cherche** : résultat produit mais non affiché (panneau caché, onglet, scroll) ; rendu dérivé du texte du modèle au lieu des données d'exécution ; troncature d'affichage sans moyen d'obtenir la suite ; formatage cassé (markdown, devises `$`, apostrophes, clôtures partagées avec le flux) ; langue de l'UI différente de la langue détectée ; indication de progression absente (« c'est lent » = « je ne vois rien ») ; liens/identifiants recopiés par le modèle au lieu d'être injectés ; composants qui s'effacent sur certaines routes ; thème (contraste, mode clair/sombre).
**Sondes** : chemins de rendu pour chaque type de résultat ; composant par type de sortie : existe-t-il ? ; `dangerouslySetInnerHTML|innerHTML|overflow:hidden|display:none|hidden|truncate|line-clamp|ellipsis`.
**Symptômes** : « ça a marché mais je n'ai rien vu », carte vide, texte coupé net.

## L12 Données et persistance

**Question** : ce qui est écrit est-il cohérent, durable, retrouvable ?
**Cherche** : migrations non appliquées ou journal désynchronisé ; schéma du code ≠ schéma de la base ; transactions absentes là où il en faut (ou drivers qui n'en supportent pas) ; écritures non atomiques ; clés/unique manquants ; index absents (requête lente à l'échelle) ; données orphelines ; champs écrits jamais lus ; type de colonne inadapté (dimension d'embedding, texte vs vecteur) ; sauvegardes ; fuseaux/formats de dates ; suppression logique non filtrée.
**Sondes** : migrations vs introspection du schéma réel ; `transaction|BEGIN|commit|rollback|unique|index|foreign key|cascade|deleted_at|default|NOT NULL`; compter les lignes réelles par table utilisée (une table à 0 ligne est une capacité jamais exercée).
**Symptômes** : « table inexistante » en prod seulement, doublons, données disparues, requête qui rampe quand le volume monte.

## L13 Configuration, environnements, déploiement

**Question** : le système construit, déployé et lancé réellement se comporte-t-il comme celui testé ?
**Cherche** : variable d'environnement manquante en prod (ou déclarée mais non lue) ; défaut différent selon l'environnement ; flag activé seulement en dev ; build qui retire du code ou des permissions (tree-shaking, capacités de fenêtres) ; client pointé vers un serveur de dev ; région du compute ≠ région de la base (latence) ; ressources statiques absentes du paquet ; CSP/CORS ; scheduler/cron hors-processus qui n'est jamais branché en prod ; artefact `dist/` périmé ; secrets en clair ; documentation du dépôt qui a dérivé de la réalité (commande de test qui ne démarre pas, scripts morts).
**Sondes** : toutes les lectures d'env (`process.env|os.environ|env::var|getenv|import.meta.env`) vs ce qui est défini ; fichiers `.env.example`, config de déploiement, CI ; diff des comportements dev/prod ; lancer réellement la commande de build.
**Symptômes** : « fonctionne seulement en dev », crons à 0 exécution, fonction qui existe localement et pas en prod.

## L14 Observabilité et diagnosabilité

**Question** : si ça échoue, le saura-t-on, et pourra-t-on trouver pourquoi vite ?
**Cherche** : appel non tracé (un chemin entier absent des traces, ce qui rend la latence mesurée trompeuse) ; métrique qui ne mesure pas ce qu'elle prétend ; logs sans identifiant de corrélation ; flush absent sur plateforme éphémère (tout perdu en silence) ; niveau de log qui coupe l'info utile ; alertes absentes ; erreurs non catégorisées ; échecs affichés sans raison à l'utilisateur ; télémétrie qui n'alimente aucune décision.
**Sondes** : `trace|span|metric|log|logger|sentry|otel|telemetry|flush|correlation|request_id`; liste des chemins critiques et pour chacun : trace ? métrique ? alerte ? ; comparer durée mesurée à durée perçue.
**Symptômes** : « on ne sait pas pourquoi », pannes découvertes par les utilisateurs.

## L15 Portes de qualité et tests

**Question** : les tests et vérifications prouvent-ils réellement que ça marche ?
**Cherche** : suite qui ne démarre pas (bonne commande ≠ celle documentée) ; tests exclus par configuration ou jamais exécutés en CI ; porte de CI rouge depuis longtemps (on apprend à l'ignorer) ; test qui dépend d'un LLM/réseau et flanche ; mocks qui remplacent le chemin réellement défaillant ; couverture lissée par les petits fichiers pendant que le cœur est à 0-10 % ; assertions triviales ; typecheck non bloquant ; absence de tests d'intégration sur les chemins critiques ; échec préexistant non documenté.
**Sondes** : lancer la commande de test **documentée** et noter ce qui se passe ; liste des fichiers de test vs ce que la config inclut ; couverture par fichier (pas globale) ; `skip|todo|xit|ignore|only|@pytest.mark.skip|continue-on-error`.
**Symptômes** : « c'est vert » mais la régression passe ; nombre de tests exécutés très inférieur au nombre existant.

## L16 Coût et échelle

**Question** : à 10× ou 100× la charge, les budgets (argent, jetons, calcul) tiennent-ils ?
**Cherche** : appels LLM/API multipliés (nombre d'appels × taille de sortie = coût et latence) ; prompt géant reconstruit à chaque tour ; N+1 ; algorithmes quadratiques ; croissance non bornée (logs, historique, cache, files) ; absence de pagination ; absence de cache là où le résultat est stable ; pas de plafond de dépense ; tâches parallèles non coordonnées qui épuisent un quota ; reconstruction côté client de données volumineuses (catalogue dans le bundle).
**Sondes** : boucles contenant des appels I/O ; taille des payloads ; `for ... await|map(async|SELECT in loop|.all()|findMany() sans limit`; tokens consommés par requête type (mesurés si télémétrie).
**Symptômes** : facture/latence qui explose avec l'usage, mémoire ou base qui grossit sans fin.

## L17 Flux humain et expérience

**Question** : un utilisateur réel peut-il mener la demande à bout sans être bloqué par la conception ?
**Cherche** : impasse (pas de prochaine étape, pas de retour arrière) ; trop de confirmations ou de choix ; vocabulaire interne exposé ; premier lancement/onboarding qui ne montre aucune étape ; permissions à accorder sans explication ; erreurs incompréhensibles ; raccourcis qui entrent en conflit entre eux (un raccourci global qui bloque un composeur flottant) ; accessibilité (clavier, lecteur d'écran, contrastes) ; mise en page cassée (mobile, petits écrans, fenêtres) ; états vides/chargement/erreur manquants ; capacité enfouie que personne ne trouve.
**Sondes** : parcourir les scénarios de la phase 1 comme un utilisateur ; recenser états (vide/chargement/erreur/succès) par écran ; écouteurs d'événements globaux ; texte visible vs vocabulaire du public cible.
**Symptômes** : « je ne savais pas que ça existait », abandon à une étape précise, support qui répète toujours la même explication.

---

## Lentilles sur mesure

Quand la demande y invite (conformité, accessibilité, i18n, énergie, rétrocompatibilité, vie privée…), crée une lentille `X1…` : une question, ce qu'on cherche, des sondes, des symptômes, au même format. Déclare-la dans `ledger.py init --extra-lens`.

## Interactions à chercher systématiquement

1. Délai amont < délai aval (le client abandonne avant le serveur).
2. Plafond (outils, éléments, jetons) < taille de l'ensemble qu'il doit traiter.
3. Retries × concurrence > capacité du pool ou du quota.
4. Compression de contexte × protocole appel/résultat d'outil.
5. Garde appliquée sur une porte d'entrée, absente sur les autres.
6. Repli de robustesse qui masque l'échec que la supervision devait voir.
7. Dev ≠ prod : transport, adresse, flags, régions, permissions de build.
8. Alias/tables de correspondance définis deux fois et qui divergent.
9. Capacité complète mais derrière une catégorie/un planificateur qui ne la choisit jamais.
10. Test vert qui remplace par un mock exactement le composant défaillant.
