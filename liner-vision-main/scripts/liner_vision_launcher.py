from __future__ import annotations

import os
import shutil
import socket
import subprocess
import sys
import time
import webbrowser
from pathlib import Path


def base_dir() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


def porta_disponivel(porta: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            sock.bind(("127.0.0.1", porta))
            return True
        except OSError:
            return False


def escolher_porta(inicio: int = 8517) -> int:
    for porta in range(inicio, inicio + 20):
        if porta_disponivel(porta):
            return porta
    raise RuntimeError("Nenhuma porta local disponivel entre 8517 e 8536.")


def candidatos_python() -> list[list[str]]:
    candidatos: list[list[str]] = []
    variavel = os.environ.get("LINER_VISION_PYTHON")
    if variavel:
        candidatos.append([variavel])

    python_spyder = Path.home() / "AppData" / "Local" / "spyder-6" / "python.exe"
    if python_spyder.exists():
        candidatos.append([str(python_spyder)])

    for nome in ("py", "python"):
        caminho = shutil.which(nome)
        if caminho:
            candidatos.append([caminho])

    return candidatos


def escolher_python() -> list[str]:
    for comando in candidatos_python():
        teste = subprocess.run(
            comando + ["-c", "import streamlit, cv2, fitz"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            text=True,
        )
        if teste.returncode == 0:
            return comando

    raise RuntimeError(
        "Nao encontrei um Python local com as dependencias do Liner Vision. "
        "Instale as dependencias com: python -m pip install -r requirements.txt"
    )


def aguardar_e_abrir(url: str, segundos: int = 4) -> None:
    time.sleep(segundos)
    webbrowser.open(url)


def main() -> int:
    pasta = base_dir()
    app = pasta / "app.py"
    if not app.exists():
        print("Nao encontrei o arquivo app.py ao lado do executavel.")
        input("Pressione ENTER para fechar.")
        return 1

    try:
        python = escolher_python()
        porta = escolher_porta()
    except Exception as exc:
        print(str(exc))
        input("Pressione ENTER para fechar.")
        return 1

    url = f"http://127.0.0.1:{porta}"
    comando = python + [
        "-m",
        "streamlit",
        "run",
        str(app),
        "--server.address",
        "127.0.0.1",
        "--server.port",
        str(porta),
        "--server.headless",
        "true",
        "--server.fileWatcherType",
        "none",
        "--browser.gatherUsageStats",
        "false",
    ]

    print("Iniciando Liner Vision...")
    print(f"Endereco local: {url}")
    print("Feche esta janela para encerrar o sistema local.")

    ambiente = os.environ.copy()
    ambiente.setdefault("STREAMLIT_BROWSER_GATHER_USAGE_STATS", "false")

    processo = subprocess.Popen(comando, cwd=str(pasta), env=ambiente)
    try:
        aguardar_e_abrir(url)
        return processo.wait()
    except KeyboardInterrupt:
        processo.terminate()
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
