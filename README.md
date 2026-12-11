<div align="center">

# ranker-skills

*Deux skills pour agents IA — améliorer avec preuve, auditer sans angle mort.*

</div>

---

## Skills

| Skill | En une phrase | Déclencheur type |
|---|---|---|
| [**council**](council/README.md) | Améliorer une fonctionnalité par rounds notés /10 par un conseil LLM indépendant, jusqu'à la cible. | « améliore X jusqu'à 9/10 » |
| [**deep-audit**](deep-audit/README.md) | Trouver tous les goulots d'étranglement d'un système, preuves à l'appui, puis livrer le plan de résolution. | « audite les capacités du chat, ne laisse rien au hasard » |

## Installation

Copiez le dossier du skill dans le répertoire des skills de votre agent — tel quel, rien à builder.

```bash
git clone https://github.com/ranker-002/ranker-skills.git /tmp/ranker-skills

# Claude Code
cp -R /tmp/ranker-skills/council /tmp/ranker-skills/deep-audit ~/.claude/skills/

# OpenCode / Codex (ou tout agent lisant .agents/skills)
cp -R /tmp/ranker-skills/council /tmp/ranker-skills/deep-audit ~/.agents/skills/
```

Puis invoquez le skill par son nom — `$council`, `$deep-audit` — ou décrivez simplement la tâche : les deux skills se déclenchent aussi sur des formulations libres.

## Licence

[MIT](LICENSE) — faites-en ce que vous voulez.
