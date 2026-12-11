<div align="center">

# council

*Améliorer par rounds notés — jusqu'à la note cible.*

</div>

---

Une boucle fermée, pilotée par la preuve :

```
mesurer → améliorer → commiter → le conseil note → répéter
```

À chaque round, un **conseil LLM indépendant**, en thread neuf, note le résultat réel d'un banc — jamais les intentions du code. On avance jusqu'à la cible (10/10 par défaut), ou jusqu'au plafond prouvé.

## Comment ça marche

1. **Round 0** — une grille de notation figée (3 à 6 critères), un banc réel sur les vrais points d'entrée, une baseline mesurée. Pas de banc mesurable, pas de départ.
2. **Boucle** — le plus petit changement complet qui règle l'écart n° 1 du verdict précédent, tests verts, re-mesure, un commit par round.
3. **Arrêt** — cible atteinte, ou plateau sur un mur externe (secret, quota, réseau) : la boucle s'arrête et nomme exactement l'action qui débloque.

## Déclencher

> « lance un council sur la recherche web, cible 9/10 »
>
> « améliore le checkout jusqu'à 8/10 »

Le skill pose alors ses trois questions avant tout code : la cible, le modèle du conseil (le même pour tous les rounds), et la fonctionnalité en une phrase.

## Contenu

- [`SKILL.md`](SKILL.md) — le protocole complet : banc, boucle, brief du conseil, règles d'arrêt, pièges appris en conditions réelles.

[← ranker-skills](../README.md) · [MIT](../LICENSE)
