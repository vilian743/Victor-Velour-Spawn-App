import hashlib
import json
import os
import subprocess
import sys
import tempfile
import uuid
from pathlib import Path
from urllib.request import Request, urlopen


def version_tuple(version):
    morceaux = version.strip().lstrip("vV").split(".")
    try:
        return tuple(int(morceau) for morceau in morceaux)
    except ValueError:
        return None


def powershell_quote(texte):
    return "'" + str(texte).replace("'", "''") + "'"


def lancer_mise_a_jour_si_disponible(version_actuelle, proprietaire, depot):
    # La mise à jour automatique sera ajoutée pour Mac séparément.
    if sys.platform != "win32" or not getattr(sys, "frozen", False):
        return False

    url_api = (
        f"https://api.github.com/repos/{proprietaire}/{depot}/releases/latest"
    )
    requete = Request(
        url_api,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "VictorVelour-Updater",
        },
    )

    fichier_temporaire = None
    script_powershell = None

    try:
        with urlopen(requete, timeout=8) as reponse:
            release = json.loads(reponse.read().decode("utf-8"))

        version_disponible = version_tuple(release.get("tag_name", ""))
        version_installee = version_tuple(version_actuelle)

        if (
            version_disponible is None
            or version_installee is None
            or version_disponible <= version_installee
        ):
            return False

        asset = next(
            (
                element
                for element in release.get("assets", [])
                if element.get("name") == "VictorVelour.exe"
            ),
            None,
        )
        if asset is None:
            return False

        dossier_temporaire = Path(tempfile.gettempdir())
        fichier_temporaire = dossier_temporaire / (
            f"VictorVelour-update-{uuid.uuid4().hex}.exe"
        )

        telechargement = Request(
            asset["browser_download_url"],
            headers={"User-Agent": "VictorVelour-Updater"},
        )

        hash_sha256 = hashlib.sha256()
        with urlopen(telechargement, timeout=30) as reponse:
            with fichier_temporaire.open("wb") as fichier:
                while True:
                    bloc = reponse.read(1024 * 1024)
                    if not bloc:
                        break
                    fichier.write(bloc)
                    hash_sha256.update(bloc)

        empreinte_attendue = asset.get("digest")
        if empreinte_attendue:
            empreinte_attendue = empreinte_attendue.removeprefix("sha256:")
            if hash_sha256.hexdigest().lower() != empreinte_attendue.lower():
                fichier_temporaire.unlink(missing_ok=True)
                return False

        application = Path(sys.executable).resolve()
        sauvegarde = application.with_suffix(".exe.old")
        script_powershell = dossier_temporaire / (
            f"VictorVelour-update-{uuid.uuid4().hex}.ps1"
        )

        script = f"""
$ErrorActionPreference = 'Stop'
$processIdToWait = {os.getpid()}
$source = {powershell_quote(fichier_temporaire)}
$target = {powershell_quote(application)}
$backup = {powershell_quote(sauvegarde)}

while (Get-Process -Id $processIdToWait -ErrorAction SilentlyContinue) {{
    Start-Sleep -Milliseconds 500
}}

try {{
    if (Test-Path -LiteralPath $target) {{
        Move-Item -LiteralPath $target -Destination $backup -Force
    }}

    Move-Item -LiteralPath $source -Destination $target -Force
    Start-Process -FilePath $target

    if (Test-Path -LiteralPath $backup) {{
        Remove-Item -LiteralPath $backup -Force
    }}
}}
catch {{
    if ((Test-Path -LiteralPath $backup) -and
        -not (Test-Path -LiteralPath $target)) {{
        Move-Item -LiteralPath $backup -Destination $target -Force
    }}

    if (Test-Path -LiteralPath $target) {{
        Start-Process -FilePath $target
    }}
}}
"""
        script_powershell.write_text(script, encoding="utf-8")

        subprocess.Popen(
            [
                "powershell.exe",
                "-NoProfile",
                "-ExecutionPolicy",
                "Bypass",
                "-WindowStyle",
                "Hidden",
                "-File",
                str(script_powershell),
            ],
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )

        return True

    except Exception:
        if fichier_temporaire and fichier_temporaire.exists():
            fichier_temporaire.unlink(missing_ok=True)
        return False