import subprocess
import sys
import shutil
from pathlib import Path

PASTA = Path(__file__).resolve().parent


def executar(comando, descricao):
    print(f"\n{'=' * 50}")
    print(descricao)
    print("=" * 50)

    subprocess.run(
        comando,
        cwd=PASTA,
        check=True
    )


def main():

    # 1. Gerar Verilog e configurar os pinos
    executar(
        [sys.executable, "main.py"],
        "1. GERANDO VERILOG E CONFIGURANDO PINOS"
    )

    # 2. Verificar ferramentas do Quartus
    for ferramenta in ["quartus_sh", "quartus_pgm"]:
        if shutil.which(ferramenta) is None:
            raise RuntimeError(
                f"{ferramenta} nao encontrado. "
                "Configure o caminho do Quartus no PATH."
            )

    # 3. Compilar para o FPGA MAX 10
    executar(
        ["quartus_sh", "--flow", "compile", "top"],
        "2. COMPILANDO PROJETO"
    )

    # 4. Verificar arquivo gerado
    arquivo_sof = PASTA / "output_files" / "top.sof"

    if not arquivo_sof.exists():
        raise FileNotFoundError(
            "Arquivo top.sof nao foi gerado!"
        )

    # 5. Gravar na DE10-Lite
    executar(
        [
            "quartus_pgm",
            "-c", "1",
            "-m", "jtag",
            "-o", f"p;{arquivo_sof}"
        ],
        "3. GRAVANDO FPGA"
    )

    print("\nFPGA PROGRAMADA COM SUCESSO!")


if __name__ == "__main__":
    try:
        main()
    except (subprocess.CalledProcessError, OSError, RuntimeError) as erro:
        print(f"\nERRO: {erro}")
        sys.exit(1)