"""O site do projeto (MkDocs) inteiro num PDF, com capa e sumário.

Gerado pelo BEDA. Rode com:  uv run python -m src.deployment.pdf_site

1. ``mkdocs build`` monta o site numa pasta temporária (o site/ do projeto não é tocado);
2. o plugin print-site, que já está no mkdocs.yml do template, junta todas as páginas numa só;
3. o Edge ou o Chrome, sem janela (headless), imprime essa página em reports/site-do-projeto.pdf.

Precisa de um navegador baseado no Chromium instalado (Edge vem com o Windows). Se você editar
este arquivo e apagar a linha "Gerado pelo BEDA", o app deixa de sobrescrevê-lo.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
SAIDA = RAIZ / "reports" / "site-do-projeto.pdf"

CANDIDATOS = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"),
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
]


def navegador() -> str:
    for nome in (
        "msedge",
        "chrome",
        "google-chrome",
        "chromium",
        "chromium-browser",
        "microsoft-edge",
    ):
        achado = shutil.which(nome)
        if achado:
            return achado
    for caminho in CANDIDATOS:
        if Path(caminho).exists():
            return caminho
    raise SystemExit("Nenhum Edge ou Chrome encontrado: instale um deles para gerar o PDF do site.")


def main() -> Path:
    with tempfile.TemporaryDirectory(prefix="site-pdf-") as tmp:
        site = Path(tmp) / "site"
        print("Montando o site com o mkdocs…", flush=True)
        r = subprocess.run(
            [sys.executable, "-m", "mkdocs", "build", "--site-dir", str(site)], cwd=RAIZ
        )
        if r.returncode:
            raise SystemExit("O mkdocs build falhou: veja as mensagens acima.")
        pagina = next(
            (
                p
                for p in (site / "print_page" / "index.html", site / "print_page.html")
                if p.exists()
            ),
            None,
        )
        if pagina is None:
            raise SystemExit(
                "O site não tem a página de impressão: confira se o plugin print-site está no mkdocs.yml."
            )
        SAIDA.parent.mkdir(parents=True, exist_ok=True)
        exe = navegador()
        print(f"Imprimindo com {Path(exe).name}…", flush=True)
        perfil = Path(tmp) / "perfil"  # perfil descartável: não mexe no navegador do usuário
        r = subprocess.run(
            [
                exe,
                "--headless",
                "--disable-gpu",
                "--no-first-run",
                f"--user-data-dir={perfil}",
                "--no-pdf-header-footer",
                "--virtual-time-budget=30000",
                "--run-all-compositor-stages-before-draw",
                f"--print-to-pdf={SAIDA}",
                pagina.as_uri(),
            ],
            capture_output=True,
            text=True,
            timeout=600,
        )
        if not SAIDA.exists():
            raise SystemExit(f"O navegador não gerou o PDF.\n{r.stderr[-2000:]}")
    print(
        f"PDF do site gravado em {SAIDA.relative_to(RAIZ).as_posix()} ({SAIDA.stat().st_size / 1e6:.1f} MB)"
    )
    return SAIDA


if __name__ == "__main__":
    main()
