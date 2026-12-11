# Équipe d'agents : découpage, briefs, format de sortie

Sommaire : Principe · Équipe par défaut · Comment découper selon la cible · Gabarit de brief · Format de sortie JSON · Brief du vérificateur · Réception et relance · Sans sous-agents

## Principe

L'équipe est un outil pour deux choses : **couvrir large** (beaucoup de zones à balayer en parallèle) et **raisonner profond** (quelques chaînes causales difficiles). On n'attribue pas par taille de fichier mais par **nature du raisonnement** :

- **Énumérer / comparer / compter** (listes d'outils, de constantes, d'env, de timeouts, de catch muets, de tests) → modèle rapide, tâche fermée, format strict. C'est le rôle des Haiku `high`.
- **Relier plusieurs endroits pour expliquer un comportement** (routage → catalogue → contrat → exécution) → Sonnet. `medium` quand la chaîne tient en 2-3 fichiers, `high` quand elle traverse toute la pile ou qu'il faut réfuter.
- **Arbitrer et vérifier** → jamais l'auteur du constat. Le Sonnet `high` sert de vérificateur adverse en phase 4.

## Équipe par défaut (8 agents, un seul tour, en parallèle)

| # | Agent | Modèle · effort | Zone (à adapter à la cible) | Lentilles principales |
|---|---|---|---|---|
| 1 | Balayeur-Inventaire | haiku · high | inventaire exhaustif des capacités déclarées / implémentées / exercées ; diff des trois ensembles | L01, L02 |
| 2 | Balayeur-Limites | haiku · high | toutes les constantes de plafond, délai, taille, quota ; où chacune est lue ; comparaison entre couches | L04, L05 |
| 3 | Balayeur-Erreurs | haiku · high | tous les `catch`/échecs/fallbacks/stubs/no-op ; fonctions à effet de bord sans preuve d'effet | L10 |
| 4 | Balayeur-Config | haiku · high | lectures d'env, flags, endpoints en dur, différences dev/prod, build/paquet, dépendances et versions, capacités/permissions de plateforme | L09, L13, L08 |
| 5 | Balayeur-Qualité | haiku · high | tests existants vs exécutés, commandes documentées vs réelles, couverture par fichier, observabilité (traces, métriques, logs) | L15, L14 |
| 6 | Analyste-Contrats | sonnet · medium | schémas, validation, nommage des champs, alias, routage/sélection, formes de sortie et rendu | L02, L03, L11 |
| 7 | Analyste-État | sonnet · medium | état, contexte, cache, persistance, données, concurrence/ressources, coût/échelle | L06, L07, L12, L16 |
| 8 | Traceur-Senior | sonnet · high | traces de bout en bout des scénarios critiques de la phase 1 ; interactions entre limites ; flux humain ; puis vérification adverse en phase 4 | L17 + toutes (transverse) |

Ajuste les zones au type de cible (`target-types.md`). Exemples d'adaptation : pour un pipeline de données, « Balayeur-Inventaire » liste les étapes et sources ; pour un app mobile, « Balayeur-Config » ajoute permissions OS et alignement SDK ; pour un process non logiciel, les balayeurs deviennent « collecte de faits » (historiques, délais) et les analystes interprètent.

**Chevauchement voulu** : chaque lentille doit être couverte par au moins un agent, et les lentilles à fort risque (L01, L04, L05, L10) par deux angles différents (un balayage mécanique + une trace). Deux agents qui trouvent la même chose = confiance accrue ; un seul qui trouve = à vérifier.

Si l'utilisateur impose une autre composition, utilise-la. Si la cible est minuscule, réduis les agents mais garde toutes les lentilles.

## Comment découper selon la cible

1. Après la phase 1, écris la liste des **zones** (dossiers/modules/couches) et la liste des **lentilles**.
2. Vérifie qu'aucune zone critique n'est orpheline et qu'aucune lentille n'est sans agent.
3. Donne à chaque Balayeur une **zone transverse mécanique** (une lentille ou deux, sur toute la cible) plutôt qu'un dossier : un balayeur par lentille sur toute la base trouve plus de défauts qu'un balayeur par dossier, parce que la comparaison entre couches est là où naissent les goulots.
4. Réserve les chemins critiques (les scénarios de la phase 1) au Traceur-Senior et à l'Analyste concerné.

## Gabarit de brief (à remplir et passer tel quel)

```
Tu es <ROLE> dans un audit en lecture seule. Tu ne modifies RIEN dans la cible
(aucune écriture, aucun commit, aucune migration, aucun envoi, aucun appel payant).
Tu peux lire, chercher, exécuter des commandes de lecture/tests locaux sans effet de bord.

CONTRAT D'AUDIT
<objet / question / périmètre / axe, 5-10 lignes>

INVENTAIRE (capacités à couvrir)
<liste C01… avec nom et point d'entrée, ou la famille>

TA ZONE
<dossiers / couches / mécanismes précis>

TES LENTILLES
<ids + texte des questions et sondes copiés de bottleneck-taxonomy.md pour ces lentilles>

TA MISSION
<tâches fermées et numérotées. Ex: « 1. Liste toutes les constantes de timeout. Pour chacune:
valeur, fichier:ligne, où elle est lue (ou "jamais lue"). 2. Compare avec la durée maximale
imposée par la plateforme. 3. Signale tout ordre incohérent entre couches. »>

RÈGLES DE PREUVE
- Chaque constat cite fichier:ligne (ou sortie de commande, requête, trace) pour CHAQUE maillon.
- Un constat sans preuve est une hypothèse: mets-le dans "not_checked" ou niveau E1.
- Cherche activement la garde/le repli qui annulerait ton constat avant de le déclarer.
- Ne conclus "ok" qu'en citant ce que tu as regardé (au moins 1 phrase).
- Dis ce que tu n'as PAS pu vérifier, sans embellir.
- Niveaux: E4 reproduit/mesuré · E3 tracé de bout en bout · E2 un seul site · E1 inférence.
- Modes: Bloque, Étrangle, Dévie, Falsifie, Ralentit, Fragilise, Aveugle.
- Gravité proposée P0..P3 (P0: bloque/falsifie une capacité centrale; P1: dégrade nettement; P2: conditions particulières; P3: latent). Défaut silencieux = un niveau au-dessus.
- Pour chaque constat: cause racine, correctif concret (où, quelle valeur/changement), critère de validation (test/mesure), effort S/M/L.

SORTIE
Écris ton résultat dans <chemin>/<agent>.json au format ci-dessous, en UTF-8 avec les accents
d'origine (jamais d'ASCII translittéré : les annexes du rapport sont générées depuis ce JSON),
et rends en réponse finale uniquement un résumé de 5 lignes + le chemin du fichier.
Aucune prose hors du JSON.
```

## Format de sortie JSON (consommé par `ledger.py merge`)

```json
{
  "agent": "balayeur-limites",
  "cells": [
    {"cap": "C03", "lens": "L04", "status": "finding", "finding": "f1", "note": "plafond 15 vs 523 outils"},
    {"cap": "C04", "lens": "L04", "status": "ok", "note": "aucune constante de plafond sur ce chemin (lu a.ts:10-80)"},
    {"cap": "*", "lens": "L05", "status": "ok", "note": "balayage de tous les timeouts (grep timeout|deadline, 14 occurrences) : tous cohérents avec la plateforme"}
  ],
  "findings": [
    {
      "ref": "f1",
      "title": "Seuls 15 outils sont exposés au modèle sur 523 déclarés",
      "mode": "Étrangle",
      "severity": "P1",
      "evidence_level": "E3",
      "caps": ["C03"],
      "lenses": ["L04", "L01"],
      "evidence": ["src/catalog.ts:120 MAX_TOOLS = 15", "src/catalog.ts:131 slice(0, MAX_TOOLS)", "src/tools/index.ts: 523 entrées"],
      "root_cause": "…",
      "impact": "…ce que l'utilisateur voit…",
      "fix": "…où et quelle valeur / quel changement…",
      "validation": "…test ou mesure qui prouve la correction…",
      "effort": "S",
      "depends_on": []
    }
  ],
  "new_caps": ["Capacité découverte hors inventaire"],
  "not_checked": [{"what": "comportement en production", "why": "pas d'accès aux logs"}]
}
```

Règles : un `status` parmi `finding | ok | na | not-checked`. `na` et `not-checked` exigent une note de raison. Une cellule `finding` pointe vers la `ref` du constat. Un constat qui liste `caps` × `lenses` rattache automatiquement ses cellules. Les cellules jokers (`"*"`) exigent une note décrivant le balayage (≥ 20 caractères) : elles servent aux balayages mécaniques globaux, pas à éviter le travail.

## Brief du vérificateur adverse (phase 4)

```
Tu es VÉRIFICATEUR adverse. Voici un constat produit par un autre agent. Ton but est de le RÉFUTER.
Constat: <JSON du constat>
1. Relis chaque fichier:ligne cité: le code dit-il vraiment cela, dans la version/branche courante ?
2. Cherche la garde, le repli, la configuration ou le chemin alternatif qui annule le problème.
3. Vérifie que le chemin est vivant (appelé en production, non réservé aux tests, flag actif).
4. Si possible, reproduis (commande, test, requête) et colle la sortie.
5. Vérifie que le correctif proposé est suffisant et ne casse rien d'évident.
Verdict: CONFIRMED / REFUTED / PLAUSIBLE (dis quelle exécution manque), avec preuves et, si CONFIRMED,
un niveau de preuve ajusté. Écris aussi si la gravité te semble juste.
```

Envoie les constats P0/P1 et tous les E1/E2 par lots de 3 à 6 au même vérificateur (le Traceur-Senior) pour limiter le coût ; les P0 un par un.

## Réception et relance

- Lis chaque sortie : JSON valide ? chaque `cells` a-t-il des notes concrètes ? des preuves citées ? Un agent qui répond « tout est ok » sans citer ce qu'il a regardé a échoué : relance sur zone plus étroite avec tâche plus fermée.
- Fusion : `ledger.py merge`. Puis `ledger.py status` pour voir ce qui reste vide, et relance ciblée sur les cellules vides (phase 5).
- Contradictions entre agents (l'un `ok`, l'autre `finding` sur la même cellule) : `finding` l'emporte à la fusion, et le constat passe par la vérification adverse.
- Un agent peut halluciner un `fichier:ligne`. Le vérificateur relit les lignes citées ; ne reprends jamais une citation sans qu'elle ait été relue au moins une fois par un autre agent ou par toi pour les P0/P1.

## Sans sous-agents

Exécute les 8 rôles en séquence toi-même, un fichier JSON par rôle, avec la même discipline : tâches fermées pour les rôles « balayeur », raisonnement causal pour les « analystes », puis la phase 4 en changeant volontairement de posture (« je veux réfuter ce constat »). La charge est plus grande ; la matrice et le `check` sont ce qui garde l'exhaustivité.
