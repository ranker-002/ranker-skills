<div align="center">

# deep-audit

*Trouver tous les goulots d'étranglement — et le prouver.*

</div>

---

Un bottleneck n'est pas qu'une lenteur : c'est tout point de la chaîne *demande → résultat* où le flux est bloqué, rétréci, dévié, falsifié ou ralenti.

| | | | |
|---|---|---|---|
| **Bloque** | ne peut pas s'exécuter | **Falsifie** | succès apparent, rien n'a eu lieu |
| **Étrangle** | plafonné en silence | **Ralentit** | hors budget temps / jetons |
| **Dévie** | part vers la mauvaise capacité | **Fragilise** | casse sous charge ou variation |
| | | **Aveugle** | on ne peut pas voir que ça échoue |

Les deux derniers modes sont les plus dangereux : personne ne les remarque.

## Comment ça marche

```
Contrat → Cartographie → Matrice → Dispatch → Vérification adverse → Rapport + plan
```

- **Matrice capacités × lentilles** — chaque capacité traversée par 17 lentilles systématiques ; la couverture se prouve, cellule par cellule, dans un registre tenu par script (`scripts/ledger.py`, stdlib seule).
- **Équipe de sous-agents** — balayeurs, analystes et traceur senior, chacun sur sa zone, aucun constat sans preuve `fichier:ligne`.
- **Vérification adverse** — chaque constat P0/P1 est tenté d'être réfuté par un agent différent avant d'entrer au rapport.
- **Plan ordonné** — correctif, critère de validation et effort pour 100 % des constats confirmés, livrés en lots selon les dépendances.

## Déclencher

> « audite les capacités du chat, ne laisse rien au hasard »
>
> « pourquoi c'est lent ? trouve les bottlenecks »
>
> « audit avant release »

## Contenu

- [`SKILL.md`](SKILL.md) — la méthode complète, phases 0 à 7.
- [`references/`](references/) — taxonomie des 17 lentilles, découpage de l'équipe, gabarits de brief, modèle de rapport.
- [`scripts/ledger.py`](scripts/ledger.py) — le registre : matrice de couverture, constats, vérifications, porte de complétude.

[← ranker-skills](../README.md) · [MIT](../LICENSE)
