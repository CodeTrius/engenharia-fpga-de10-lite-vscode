import re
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


def detectar_usb_blaster():
    resultado = subprocess.run(
        ["quartus_pgm", "-l"], cwd=PASTA, check=True,
        capture_output=True, text=True, timeout=30
    )
    cabos = re.findall(r"^\s*(\d+)\)\s+(.+)$", resultado.stdout, re.MULTILINE)
    usb = [numero for numero, nome in cabos if "usb-blaster" in nome.lower()]
    if len(usb) != 1:
        raise RuntimeError("Conecte exatamente um USB-Blaster antes de gravar.")
    return usb[0]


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

    # 5. Identificar o cabo antes de gravar na DE10-Lite
    cabo = detectar_usb_blaster()
    executar(
        [
            "quartus_pgm",
            "-c", cabo,
            "-m", "jtag",
            "-o", f"p;{arquivo_sof}"
        ],
        "3. GRAVANDO FPGA"
    )

    print("\nFPGA PROGRAMADA COM SUCESSO!")


if __name__ == "__main__":
    try:
        main()
    except (subprocess.SubprocessError, OSError, RuntimeError) as erro:
        print(f"\nERRO: {erro}")
        sys.exit(1)