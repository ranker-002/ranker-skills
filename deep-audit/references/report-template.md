# Gabarit du rapport d'audit

Le rapport sert à **agir**, pas à impressionner. Structure imposée ci-dessous (garde l'ordre ; supprime une section seulement si elle est réellement vide, en le disant). Rédige dans la langue de l'utilisateur. Court dans le corps, détaillé dans les annexes générées par `ledger.py report`.

```markdown
# Audit : <objet> (<date>)

## 1. Contrat
Objet · Question de l'utilisateur (ses mots) · Périmètre · Axe · Environnements · Moyens de preuve utilisés ·
Équipe d'agents utilisée.

## 2. Verdict
3 à 6 lignes qui répondent DIRECTEMENT à la question posée. Ex.: « Sur 48 capacités, 31 fonctionnent,
9 sont dégradées, 6 sont cassées, 2 sont inatteignables. 5 causes racines expliquent 80 % des échecs. »
Un tableau d'état par capacité (ou famille) : Fonctionne · Dégradée · Cassée · Inatteignable · Non vérifiée,
avec le constat principal en regard.

## 3. Les goulots majeurs (top 5 à 10)
Classés par gravité puis par nombre de capacités touchées. Pour chacun : une phrase de cause, une phrase
d'impact visible par l'utilisateur, l'ID du constat.

## 4. Causes racines transverses
Les mécanismes partagés qui produisent plusieurs symptômes (c'est ici qu'on gagne le plus à corriger).
Interactions entre limites découvertes.

## 5. Plan de résolution en lots
Lot 1 (débloque le reste) → Lot 2 (gains rapides) → Lot 3 (durcissement) → Lot 4 (hygiène).
Pour chaque lot : constats couverts, correctif en une ligne, effort total, test/mesure de sortie,
cellules de matrice à rejouer. Dépendances entre lots explicites. Le plan couvre 100 % des constats confirmés.

## 6. Couverture et limites
Matrice : N capacités × M lentilles, % ok / constat / n-a / non vérifié. Ce qui n'a pas pu être vérifié
et ce qu'il faudrait pour le vérifier (accès prod, clé, exécution). Échantillonnages éventuels, déclarés.

## 7. Constats réfutés
Une ligne chacun : ce qui semblait cassé et pourquoi ça ne l'est pas.

## 8. Comment rejouer
Commande du ledger, scénarios de la phase 1, dossier des preuves.

## Annexes (générées)
A couverture · B constats détaillés · C réfutés · D lots · E non vérifié
```

## Fiche d'un constat (rappel du contenu requis)

| Champ | Contenu |
|---|---|
| ID, titre | affirmation factuelle et précise (« Le plafond de 7 tours est atteint puis la tâche est notée terminée », pas « problème de boucle ») |
| Mode | Bloque · Étrangle · Dévie · Falsifie · Ralentit · Fragilise · Aveugle |
| Gravité + règle | P0-P3, avec relèvement si silencieux |
| Preuve + niveau | `fichier:ligne` à chaque maillon, sorties de commandes ; E1-E4 |
| Cause racine | le mécanisme, pas le symptôme |
| Impact | ce que voit l'utilisateur, quelles capacités, dans quelles conditions |
| Correctif | le plus petit changement suffisant : où, quoi, quelle valeur |
| Validation | test qui échoue avant/passe après, ou mesure avec seuil |
| Effort · dépendances | S/M/L ; constats à traiter avant |
| Verdict | CONFIRMED / PLAUSIBLE / REFUTED + vérificateur |

## Message de chat à la fin

Court, dans la langue de l'utilisateur : verdict en 3-6 lignes, 3 à 5 goulots majeurs avec leur correctif en une ligne, lien du rapport et du ledger, puis « ce que tu dois faire/décider ». Ne recopie pas le rapport.

## Quand l'utilisateur a posé une question étroite

Un audit ciblé (« pourquoi X est lent ») garde la structure mais raccourcit : le contrat tient en 3 lignes, le verdict est la réponse à la question, le plan est une liste ordonnée, la matrice est réduite aux capacités/lentilles concernées **sans** perdre la ligne « hors axe qui bloque quand même ».
