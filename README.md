<h1 align="center">logisim-ita-lab</h1>

<p align="center">A text-first workflow for Logisim-ITA circuit labs: parse, generate, and verify <code>.circ</code> files.</p>

<p align="center"><a href="README.zh-CN.md">简体中文</a> | English</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="License: MIT"></a>
  <img src="https://img.shields.io/badge/python-3.x-3776AB?logo=python&logoColor=white" alt="Python 3">
  <img src="https://img.shields.io/badge/Logisim--ITA-2.16.2.0-informational" alt="Logisim-ITA 2.16.2.0">
</p>

## Highlights

- **Circuits as text.** A `.circ` file is UTF-8 XML, so a circuit can be generated, diffed, and reviewed without clicking through a GUI.
- **Four verification paths, chosen by circuit kind.** Gate-level simulation for single-bit combinational logic; the real Logisim engine, vector by vector, for multi-bit combinational and sequential logic; a GUI check for transistor-level nets.
- **Measured, not guessed.** Component port coordinates were read back from Logisim-ITA 2.16.2.0 with a dump tool, and the tables record what was actually observed.
- **Stdlib-only Python.** Parser, gate-level simulator, and truth-table validator need no third-party packages. Java is needed only when the real engine has to run.
- **Knowledge base included.** `references/exp1-tasks.md`, `exp4-tasks.md`, `exp5-tasks.md` and `exp6-tasks.md` record Labs 1, 4, 5 and 6: logic, pins, truth tables, topologies, port coordinates, the ALU control encoding, memory output semantics, and a single-cycle CPU verification protocol.
- **Offline self-test.** `scripts/selftest.py` exercises the whole parser → generator → simulator → validator chain and needs no Java.

## Architecture

The workflow takes a problem statement plus a template `.circ`, produces one candidate `.circ`, and routes it by circuit kind to one of four verification paths; the diagram groups the paths by tool.

```text
┌───────────────────┐    ┌───────────────────┐    ┌───────────────────┐
│  Problem docx or  │    │    circ_parser    │    │  Topology design  │
│   template .circ  │───▶│  (structure JSON) │───▶│   + circlib emit  │
└───────────────────┘    └───────────────────┘    └─────────┬─────────┘
                                                            │
                                   ┌────────────────────────┘
                         ┌─────────▼─────────┐
                         │   candidate.circ  │
                         └─────────┬─────────┘
          ┌────────────────────────┴────────────────────────┐
          ▼                        ▼                        ▼
┌───────────────────┐    ┌───────────────────┐    ┌───────────────────┐
│    validate.py    │    │  Logisim-ITA GUI  │    │    CircRun.java   │
│  gate-level check │    │    manual poke    │    │  per-vector drive │
└───────────────────┘    └───────────────────┘    └───────────────────┘
  single-bit comb.         transistor level      multi-bit + sequential
```

`references/` holds the format manual, the component port table, the sequential-test protocol, and the platform notes. `SKILL.md` is the operating procedure that ties them together.

## Usage Example

```bash
# Inspect a template: main circuit name, pins, tunnels, blank areas
python scripts/circ_parser.py path/to/lab1.3.circ

# Compare a single-bit circuit against a built-in Lab 1 truth table
python scripts/validate.py path/to/lab1.3.circ --task lab1.3

# Or supply a custom truth table
python scripts/validate.py path/to/my.circ --table-file truth.json

# Replay a multi-bit vector file against a circuit directory
python scripts/check_vectors.py scripts/vectors/lab4.json --dir path/to/myshixun
```

`validate.py` exit codes: `0` every case matches, `1` a case or a pin label mismatches, `2` the circuit cannot be simulated at gate level (transistors, multi-bit buses, subcircuits, sequential parts) or the input cannot be read. `check_vectors.py` uses the same convention: `0` all rows match, `1` a row differs, `2` the circuit directory or a file is missing, the vector file is malformed, or no row was executed.

Custom truth-table format:

```json
{"inputs": ["X", "Y"], "outputs": ["F"],
 "cases": [{"in": [0, 0], "out": [0]}, {"in": [1, 1], "out": [1]}]}
```

Built-in tables cover `lab1.1` through `lab1.5`.

## Quick Install

Requirements:

| Part | Needed for | Note |
|---|---|---|
| Python 3 | every script | standard library only, no `pip install` |
| JDK 8 or newer | `CircRun.java`, `Conn`, `Dump`, `ErrLoad` | compile once with `javac` |
| Logisim-ITA 2.16.2.0 | GUI checks and the real engine | same version as the target platform |

For the Java helpers, point the scripts at your local copies through environment variables:

```bash
export LOGISIM_JAVA="<jdk>/bin/java"      # default: java on PATH
export LOGISIM_JAR="<dir>/Logisim-ITA-2.16.2.0/Logisim-ITA.jar"
export LOGISIM_TOOLS="<compiled classes dir>"   # default: tools
```

To use the repository as an agent skill, copy the folder into your skills directory (for WorkBuddy, `~/.workbuddy/skills/`). `SKILL.md` carries the frontmatter that the loader reads.

## Quick Start

```bash
git clone https://github.com/SunshineMahiru/logisim-ita-lab.git
cd logisim-ita-lab
python scripts/selftest.py
```

Expected output, produced by the repository as it stands:

```text
[1/5] 解析: 主电路 main，电路 dict_keys(['main'])
[2/5] 仿真: 8 组用例与 lab1.3 真值表一致
[3/5] 命令行: validate.py 返回 0
[4/5] 降级: 含晶体管的电路被门级仿真器拒绝
[5/5] 向量: parse_hex 与 read_value 的边界值符合预期
SELFTEST: ALL PASS
```

The self-test builds a 2-to-1 multiplexer from a minimal template, simulates all eight input combinations, runs the CLI end to end, confirms that a transistor circuit is rejected at gate level, and checks the vector parser's boundary values.

## Repository Layout

| Path | Contents |
|---|---|
| `SKILL.md` | Operating procedure: inputs and outputs, five steps, example index, stop rules |
| `references/circ-format.md` | `.circ` syntax: XML structure, library numbers, component attributes, generation rules |
| `references/components.md` | Measured port coordinates for gates, D flip-flops, registers, adders, multiplexers, splitters |
| `references/timing-verification.md` | Sequential-circuit test and acceptance protocol, plus the digital-clock reference build |
| `references/platform-notes.md` | Evaluation mechanics, clock conventions, external library references, transfer channels |
| `references/exp1-tasks.md` | The five Lab 1 tasks as a worked example and regression source |
| `references/exp4-tasks.md` | Lab 4 arithmetic parts: adders, the 32-bit barrel shifter, the ALU control encoding, and the cross-file dependency map |
| `references/exp5-tasks.md` | Lab 5 memory and datapath: ROM bitmap, RV32I data RAM, IFU/IDU interfaces, and the write / read / illegal output rule |
| `references/exp6-tasks.md` | Lab 6 single-cycle CPU: controller truth table, the program-level protocol up to `Halt`, and per-file status |
| `references/verification-log.md` | Lab 5/6 verification ledger: the method and result per task, why each check was chosen, and which labs were actually rerun |
| `KNOWN-ISSUES.md` | Outstanding tooling issues: description, impact, location and fix direction for each |
| `references/extending.md` | Six steps and a checklist for registering a new lab |
| `scripts/vectors/*.json` | Regression baselines, one file per lab (`lab4.json` today) |
| `scripts/*.py` | Parser, gate-level simulator, validator, text emitter, runner wrapper, vector checker, self-test |
| `scripts/*.java` | Headless engine driver, dangling-endpoint lister, port dumper, load-error capture |

## Verification Paths

| Circuit kind | Tool | What it proves |
|---|---|---|
| Single-bit combinational (AND/OR/NOT and friends) | `validate.py` | every row of the truth table matches |
| Multi-bit combinational (buses, multiplexers, subcircuit instances) | `check_vectors.py` (wraps `CircRun` + `runner`) | every vector row matches when read back with `snap` |
| Transistor level (including transmission gates) | Logisim-ITA GUI | the netlist behaves under manual pokes |
| Sequential (flip-flops, registers, counters) | `CircRun.java` + `runner.py` | state sequence matches per clock edge |

The sequential path also covers structural checks: `Conn` lists dangling endpoints, `Dump` prints the port coordinate a component actually exposes, and `ErrLoad` returns the load error text that the GUI would otherwise swallow.

## Scope

- The target is Logisim-ITA 2.16.2.0 and the EduCoder "Computer Organization" lab series. Other versions can differ in library numbering and port geometry.
- Platform behaviour recorded in `references/platform-notes.md` comes from one course deployment. Treat per-level details as observations to re-check, not as universal rules.
- The repository does not cover Verilog or Vivado flows, and it does not modify Logisim-ITA itself.
- Vector regression needs the circuit files themselves. The repository ships the baselines (`scripts/vectors/*.json`), not the `.circ` files; pass their directory with `--dir`.
- Lab answer topologies are teaching material for that course. Use them within the rules that apply to you.

## License

MIT. See [LICENSE](LICENSE). Copyright (c) 2026 SunshineMahiru (曦昼Sunshine).
