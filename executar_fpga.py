import os
import re
import shutil
import subprocess
from pathlib import Path

from amaranth import Elaboratable, Module, Signal
from amaranth.back import verilog


# Configurações
PASTA = Path(__file__).resolve().parent
BUILD = PASTA / "build"
PROJETO = "top"


class ControleLED(Elaboratable):

    def __init__(self):
        self.sw0 = Signal(name="sw0")
        self.led0 = Signal(name="led0")

    def elaborate(self, platform):
        m = Module()
        m.d.comb += self.led0.eq(self.sw0)
        return m


def localizar_quartus():

    caminhos = [
        Path(r"C:\intelFPGA_lite\25.1std\quartus\bin64"),
        Path(r"C:\altera_lite\25.1std\quartus\bin64"),
        Path(r"C:\intelFPGA_lite\25.1\quartus\bin64"),
    ]

    encontrado = shutil.which("quartus_sh")

    if encontrado:
        caminhos.insert(0, Path(encontrado).parent)

    raiz = os.environ.get("QUARTUS_ROOTDIR")

    if raiz:
        caminhos.insert(0, Path(raiz) / "bin64")

    for caminho in caminhos:
        sh = caminho / "quartus_sh.exe"
        pgm = caminho / "quartus_pgm.exe"

        if sh.is_file() and pgm.is_file():
            print(f"Quartus encontrado: {caminho}")
            return sh, pgm

    raise FileNotFoundError(
        "Quartus nao encontrado nos caminhos conhecidos. "
        "Verifique a pasta de instalacao."
    )


def executar(comando, descricao):

    print(f"\n--- {descricao} ---", flush=True)

    subprocess.run(
        [str(item) for item in comando],
        cwd=BUILD,
        check=True
    )


def gerar_projeto():

    BUILD.mkdir(exist_ok=True)

    circuito = ControleLED()

    codigo = verilog.convert(
        circuito,
        ports=[circuito.sw0, circuito.led0],
        name=PROJETO
    )

    (BUILD / "top.v").write_text(
        codigo,
        encoding="utf-8"
    )

    qsf = """
set_global_assignment -name FAMILY "MAX 10"
set_global_assignment -name DEVICE 10M50DAF484C7G
set_global_assignment -name TOP_LEVEL_ENTITY top
set_global_assignment -name VERILOG_FILE top.v
set_global_assignment -name PROJECT_OUTPUT_DIRECTORY output_files

set_location_assignment PIN_C10 -to sw0
set_location_assignment PIN_A8 -to led0

set_instance_assignment -name IO_STANDARD "3.3-V LVTTL" -to sw0
set_instance_assignment -name IO_STANDARD "3.3-V LVTTL" -to led0
"""

    (BUILD / "top.qsf").write_text(
        qsf.strip() + "\n",
        encoding="utf-8"
    )

    (BUILD / "top.qpf").write_text(
        'PROJECT_REVISION = "top"\n',
        encoding="utf-8"
    )

    print("Verilog e pinos gerados.")


def detectar_usb_blaster(programador):

    resultado = subprocess.run(
        [str(programador), "-l"],
        cwd=BUILD,
        capture_output=True,
        text=True
    )

    print(resultado.stdout)

    if resultado.returncode != 0:
        raise RuntimeError("Erro ao consultar o USB-Blaster.")

    cabos = re.findall(
        r"^\s*(\d+)\)\s+(.+)$",
        resultado.stdout,
        flags=re.MULTILINE
    )

    usb = [
        numero
        for numero, nome in cabos
        if "usb-blaster" in nome.lower()
    ]

    if len(usb) != 1:
        raise RuntimeError(
            "Nenhum USB-Blaster encontrado ou existem "
            "multiplos cabos conectados."
        )

    return usb[0]


def main():

    print("DE10-Lite - Compilacao e gravacao")

    quartus_sh, quartus_pgm = localizar_quartus()

    gerar_projeto()

    executar(
        [quartus_sh, "--flow", "compile", PROJETO],
        "Compilando FPGA"
    )

    sof = BUILD / "output_files" / "top.sof"

    if not sof.is_file():
        raise FileNotFoundError(
            "Compilacao nao gerou o arquivo SOF."
        )

    print("Compilacao concluida.")

    cabo = detectar_usb_blaster(quartus_pgm)

    executar(
        [
            quartus_pgm,
            "-c", cabo,
            "-m", "jtag",
            "-o", "p;output_files/top.sof"
        ],
        "Gravando FPGA"
    )

    print("\nFPGA PROGRAMADA COM SUCESSO!")


if __name__ == "__main__":
    try:
        main()
    except (OSError, subprocess.CalledProcessError) as erro:
        print(f"\nERRO: {erro}")
        raise SystemExit(1)