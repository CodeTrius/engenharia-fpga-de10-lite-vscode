from pathlib import Path

from amaranth import Elaboratable, Module, Signal
from amaranth.back import verilog


class ControleLED(Elaboratable):

    def __init__(self):
        self.sw0 = Signal(name="sw0")
        self.led0 = Signal(name="led0")

    def elaborate(self, platform):
        m = Module()

        # O LED acompanha o estado do switch
        m.d.comb += self.led0.eq(self.sw0)

        return m


# Pasta do projeto
pasta = Path(__file__).resolve().parent

# Criar circuito
projeto = ControleLED()

# Gerar Verilog
codigo_verilog = verilog.convert(
    projeto,
    ports=[projeto.sw0, projeto.led0],
    name="top"
)

(pasta / "top.v").write_text(
    codigo_verilog,
    encoding="utf-8"
)

# Configurar a FPGA e os pinos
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

(pasta / "top.qsf").write_text(
    qsf.strip() + "\n",
    encoding="utf-8"
)

# Criar arquivo do projeto Quartus
(pasta / "top.qpf").write_text(
    'PROJECT_REVISION = "top"\n',
    encoding="utf-8"
)

print("Verilog gerado: top.v")
print("Pinos configurados: top.qsf")
print("Projeto criado: top.qpf")
print("Preparado para compilar!")