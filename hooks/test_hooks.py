"""Tests des deux hooks du kit (bibliothèque standard uniquement).

Lancer depuis la racine du kit :  python hooks/test_hooks.py
Chaque test lance le vrai script avec un JSON sur stdin et vérifie le code de sortie
(0 = autorisé, 2 = bloqué), comme le fait Gemini CLI.
"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HOOKS = Path(__file__).resolve().parent


def lancer(script, entree):
    texte = entree if isinstance(entree, str) else json.dumps(entree)
    return subprocess.run([sys.executable, str(HOOKS / script)], input=texte,
                          capture_output=True, text=True, encoding="utf-8").returncode


def git(repo, *args):
    subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True)


class Base(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self._tmp.name) / "repo"
        git(self.repo.parent, "init", "-q", "-b", "develop", str(self.repo))
        git(self.repo, "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-q", "--allow-empty", "-m", "init")
        (self.repo / ".gemini").mkdir()
        (self.repo / ".gemini" / "protected-files.txt").write_text("**/src/coeur.py\n", encoding="utf-8")
        (self.repo / ".gemini" / "protected-branches.txt").write_text("recette\n", encoding="utf-8")
        (self.repo / "alembic" / "versions").mkdir(parents=True)
        (self.repo / "alembic" / "versions" / "0001_init.py").write_text("", encoding="utf-8")

    def tearDown(self):
        self._tmp.cleanup()


class ProtectFiles(Base):
    def ecrire(self, chemin, cwd=None):
        return lancer("protect_files.py", {"tool_name": "write_file",
                                           "tool_input": {"file_path": str(chemin)}, "cwd": str(cwd or self.repo)})

    def test_liste_du_kit_bloque(self):
        self.assertEqual(self.ecrire(self.repo / ".gemini" / "settings.json"), 2)
        clone = Path(self._tmp.name) / ".gemini" / "extensions" / "kit-pad"  # emplacement installé du kit
        self.assertEqual(self.ecrire(clone / "GEMINI.md"), 2)
        self.assertEqual(self.ecrire(self.repo / ".gemini" / "protected-files.txt"), 2)

    def test_liste_du_repo_bloque(self):
        self.assertEqual(self.ecrire(self.repo / "src" / "coeur.py"), 2)
        self.assertEqual(self.ecrire(str(self.repo / "SRC" / "Coeur.py").replace("/", "\\")), 2)

    def test_chemin_relatif(self):
        self.assertEqual(self.ecrire("src/coeur.py"), 2)
        self.assertEqual(self.ecrire("src/autre.py"), 0)

    def test_fichier_normal_autorise(self):
        self.assertEqual(self.ecrire(self.repo / "src" / "service.py"), 0)

    def test_migration_existante_bloquee_nouvelle_autorisee(self):
        self.assertEqual(self.ecrire(self.repo / "alembic" / "versions" / "0001_init.py"), 2)
        self.assertEqual(self.ecrire(self.repo / "alembic" / "versions" / "0002_ajout.py"), 0)

    def test_entree_invalide_laisse_passer(self):
        self.assertEqual(lancer("protect_files.py", "pas du json"), 0)
        self.assertEqual(lancer("protect_files.py", {"tool_input": {}}), 0)


class GuardGitPush(Base):
    def commande(self, cmd):
        return lancer("guard_git_push.py", {"tool_name": "run_shell_command",
                                            "tool_input": {"command": cmd}, "cwd": str(self.repo)})

    def test_push_force_sans_lease_bloque(self):
        self.assertEqual(self.commande("git push --force origin feature/x"), 2)
        self.assertEqual(self.commande("git push -f origin feature/x"), 2)
        self.assertEqual(self.commande("git push --force-with-lease origin feature/x"), 0)

    def test_branches_partagees_bloquees(self):
        self.assertEqual(self.commande("git push origin develop"), 2)
        self.assertEqual(self.commande("git push origin HEAD:main"), 2)
        self.assertEqual(self.commande("git push origin recette"), 2)  # liste du repo
        self.assertEqual(self.commande("git fetch && git push origin develop"), 2)

    def test_head_suit_la_branche_courante(self):
        self.assertEqual(self.commande("git push origin HEAD"), 2)  # sur develop
        self.assertEqual(self.commande("git push"), 2)
        git(self.repo, "checkout", "-q", "-b", "feature/x")
        self.assertEqual(self.commande("git push origin HEAD"), 0)
        self.assertEqual(self.commande("git push -u origin HEAD"), 0)
        self.assertEqual(self.commande("git push"), 0)

    def test_no_verify_bloque(self):
        self.assertEqual(self.commande("git commit --no-verify -m x"), 2)

    def test_commandes_normales_autorisees(self):
        self.assertEqual(self.commande("git status"), 0)
        self.assertEqual(self.commande("git push origin feature/x"), 0)

    def test_entree_invalide_laisse_passer(self):
        self.assertEqual(lancer("guard_git_push.py", "oops"), 0)


if __name__ == "__main__":
    unittest.main()
