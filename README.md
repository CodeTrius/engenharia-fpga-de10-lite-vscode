# VSCode-FPGA-DE10Lite

Template em **Python (Amaranth HDL)** para descrever lógica digital, gerar Verilog, configurar pinos, compilar via **Intel Quartus CLI** e gravar na placa **Terasic DE10-Lite** (`MAX 10 / 10M50DAF484C7G`) via USB-Blaster diretamente do VS Code.

## Arquivos do template

- `executar_fpga.py` — fluxo completo em um único script (gera o Verilog em `build/`, cria `.qsf`/`.qpf`, localiza o Quartus e o USB-Blaster, compila e grava o `.sof`)
- `main.py` — script alternativo que gera `top.v`, `top.qsf` e `top.qpf` na raiz do projeto
- `build_and_program.py` — executa `main.py`, compila e grava usando `quartus_sh` e `quartus_pgm` do `PATH`
- `requirements.txt` — versões do Amaranth e do backend Yosys usadas para gerar o Verilog

## Pré-requisitos

- Python 3.10+
- Intel Quartus Prime Lite (testado com caminhos padrão em `C:\intelFPGA_lite\25.1std`, `C:\altera_lite\25.1std` ou via `QUARTUS_ROOTDIR` / `PATH`)
- Placa Terasic DE10-Lite conectada via USB-Blaster

## Como usar

1. Crie um novo repositório no GitHub clicando em **Use this template** e clone-o localmente.
2. Crie e ative o ambiente virtual e instale as dependências:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

3. Para verificar a instalação sem conectar a placa, execute `python main.py` e confira os arquivos `top.v`, `top.qsf` e `top.qpf`.

4. Execute o fluxo integrado (recomendado):

```powershell
python executar_fpga.py
```

Ou utilize o par alternativo (com `quartus_sh` e `quartus_pgm` no `PATH`):

```powershell
python build_and_program.py
```

O exemplo inicial implementa `led0 = sw0` (`PIN_C10` → `PIN_A8`) para validar a cadeia completa de geração, síntese e gravação antes de expandir seus módulos Amaranth.
