"""Публикация чистой копии проекта в отдельную ветку GitHub без изменения main."""

import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = "https://github.com/Matvey-web1/Python-Project"
BRANCH = "besspredel"


def publish(repo=REPO):
    if not shutil.which("git"):
        raise SystemExit("Для публикации нужен Git.")
    with tempfile.TemporaryDirectory() as work:
        dest = Path(work).resolve() / "project"

        def git(*args):
            subprocess.run(["git", *args], cwd=dest, check=True)

        subprocess.run(
            ["git", "clone", "--branch", "main", repo + ".git", str(dest)], check=True
        )
        git("switch", "-c", BRANCH)
        paths = (
            (ROOT / "scripts" / "release.txt").read_text(encoding="utf-8").splitlines()
        )
        for name in paths:
            src = ROOT / name
            target = dest / name
            if not src.resolve().is_relative_to(
                ROOT
            ) or not target.resolve().is_relative_to(dest):
                raise SystemExit("Ошибка пути")
            if src.is_symlink() or name.startswith(".env") and name != ".env.example":
                raise SystemExit("В списке есть недопустимый файл")
            if target.exists() and name != "README.md":
                raise SystemExit(
                    f"В main уже есть {name}. Автоматическая загрузка остановлена."
                )
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, target)
        git("add", "--", *paths)
        git("diff", "--cached", "--stat")
        git(
            "commit",
            "-m",
            "Build BESSPREDEL storefront, FastAPI services and integration tests",
        )
        git("push", "origin", "HEAD:refs/heads/" + BRANCH)
        print(repo + "/tree/" + BRANCH)
        print(repo + "/actions")


if __name__ == "__main__":
    try:
        publish()
    except subprocess.CalledProcessError:
        raise SystemExit(
            "Проверьте настройки Git, доступ к GitHub и существование ветки besspredel. Принудительная запись не используется."
        )
