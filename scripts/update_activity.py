#!/usr/bin/env python3
"""Atualiza a seção de atividade recente do README do perfil.

Busca os repositórios públicos com push mais recente do usuário e
reescreve o trecho entre os marcadores RECENT:START e RECENT:END.
Roda diariamente via GitHub Actions.
"""

import json
import os
import re
import urllib.request
from datetime import datetime

USER = "4-Gui-in-range"
README = os.path.join(os.path.dirname(__file__), "..", "README.md")


def fetch_repos():
    req = urllib.request.Request(
        f"https://api.github.com/users/{USER}/repos?sort=pushed&per_page=30&type=owner",
        headers={"Accept": "application/vnd.github+json", "User-Agent": "profile-readme-bot"},
    )
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def main():
    repos = [r for r in fetch_repos() if not r["fork"] and r["name"] != USER][:5]
    lines = []
    for repo in repos:
        pushed = datetime.fromisoformat(repo["pushed_at"].replace("Z", "+00:00"))
        date = pushed.strftime("%d/%m/%Y")
        desc = (repo.get("description") or "").strip()
        suffix = f" — {desc}" if desc else ""
        lines.append(f"- [{repo['name']}]({repo['html_url']}){suffix} · atualizado em {date}")
    block = "\n".join(lines) if lines else "- Sem atividade pública recente."

    with open(README, encoding="utf-8") as fh:
        content = fh.read()
    new = re.sub(
        r"(<!-- RECENT:START -->).*?(<!-- RECENT:END -->)",
        lambda m: f"{m.group(1)}\n{block}\n{m.group(2)}",
        content,
        flags=re.DOTALL,
    )
    if new != content:
        with open(README, "w", encoding="utf-8") as fh:
            fh.write(new)
        print("README atualizado.")
    else:
        print("Sem mudanças.")


if __name__ == "__main__":
    main()
