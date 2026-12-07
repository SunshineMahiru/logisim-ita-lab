---
name: logisim-ita-lab
description: 完成头歌「计算机组成原理」实验的 Logisim-ITA 电路设计：从题面提取引脚与真值表、以文本方式生成 .circ 电路、按电路类型选择门级仿真或真实引擎验收。本 skill 应在用户给出 Logisim 实验题目或 .circ 模板，要求绘图、补全或验证电路时使用；涉及 Logisim、.circ、头歌、EduCoder、数字逻辑、CMOS、多路选择器、触发器、时序电路、加法器、ALU、移位器、存储器、数据通路、单周期 CPU、ROM、RAM 时同样适用。
license: MIT
agent_created: true
---

# Logisim-ITA 实验电路设计

## 概述

头歌平台的「计算机组成原理」实验以 **Logisim-ITA 2.16.2.0**（意大利分支）为编辑器。平台下发
模板 `.circ`（含输入/输出引脚、隧道标签、提示文字），在其上补电路，评测端加载文件并用真值表
判定通过。

`.circ` 是 **UTF-8 编码的 XML**，可完全用文本编辑。工作流为：读题 → 设计拓扑 → 生成 XML →
验证。组合逻辑用门级仿真器对拍；多比特与时序电路驱动真实引擎，规程见
`references/timing-verification.md`。

## 何时使用

- 用户给出实验题目（`.docx` 或文字 + 电路图），要求「做这道 Logisim 实验 / 画这个电路」。
- 用户给出模板 `.circ` 与要求，需要生成或补全电路。
- 需要验证某个 `.circ` 是否符合给定真值表。
- 涉及同步时序部件、运算部件（加法器 / ALU / 移位器）、存储器与数据通路、单周期 CPU。

## 输入与输出

| 类别 | 是否必需 | 缺失时的处理 |
|---|---|---|
| 题目（docx / 文字 / 电路图） | 必需 | 只有一句描述时，先问功能与引脚，不凭猜开工 |
| 模板 `.circ` | 有评测时必需 | 无模板只输出拓扑与网表建议，并声明「未在平台模板上验证」 |
| 真值表 / 测试向量 | 必需 | 题面无表先向用户索要；不得自造判定标准 |
| 实现约束（用门 / 晶体管 / 传输门 / 子电路） | 必需 | 未说明时按「基本逻辑门」默认，并在交付里声明 |

产出必须凑齐两样：**完整的 `.circ` 文本**（可直接保存）与**验证结论**（通过 / 未通过 / 无法
自动验证，附实际命令与输出）。只给拓扑、只给脚本或只下结论都算未完成。

## 工作流程

按顺序执行，每步留下可复用的中间结果。

### 第 1 步：提取题目需求

从题面提取四要素：

1. **逻辑表达式 / 功能**（如 `F = XY + YZ + XZ`、`Y = D0·~S + D1·S`）。
2. **输入/输出引脚 label 与顺序**（必须与模板一致，评测靠 label 识别端口）。
3. **真值表 / 样例输出**（判定标准，用于第 5 步验证）。
4. **实现约束**（「用基本逻辑门」「禁止用逻辑门，只用晶体管」「用传输门」「封装成子电路」）。

题面是 `.docx` 时先解包，临时目录用 `mktemp -d`，不写死固定路径：

```bash
WORK=$(mktemp -d) && unzip -o 题目.docx -d "$WORK" && cat "$WORK/word/document.xml"
```

真值表通常在「测试说明 / 样例输出」段。已做过的关卡直接查对应的 `references/expN-tasks.md`
（实验1、4、5、6 已沉淀；实验2、3 的结论散见 `platform-notes.md` 与
`timing-verification.md`），不要重复解析 docx。

### 第 2 步：读取模板 .circ

在 skill 目录内执行：

```bash
python scripts/circ_parser.py <模板.circ>
```

关注三处：

- `<main name="...">` 指定的主电路名（可能不叫 `main`，如 `cmos_or`、`Shifter32`、`ALU`）。
- 已有 Pin（label、input/output）、Tunnel（label）、Text 提示，这些**必须原样保留**。
- 空白区域，用于放置新组件。

### 第 3 步：设计电路拓扑

按实现约束选组件：

| 约束 | 组件 | lib |
|------|------|-----|
| 基本逻辑门 | AND/OR/NOT（及 NAND/NOR/XOR/XNOR）Gate | 1 |
| 只用晶体管 | Transistor（PMOS=默认 / `type="n"`=NMOS）+ Power/Ground | 0 |
| 传输门 | Transistor `gate="br"` | 0 |
| 子电路级联 | 定义 `<circuit name>` + 实例化 `<comp name>` | — |

同类题目直接复用对应 `references/expN-tasks.md` 里的拓扑与坐标，只做平移，不重新发明。新拓扑
遵循：信号从左到右、输入 Tunnel 在上、输出在下或右。

### 第 4 步：生成 .circ XML

语法与坐标规则以 `references/circ-format.md` 为准，组件端口坐标以 `references/components.md`
为准。生成时守住三条：

- **只增不改**：在目标 `<circuit>` 块内新增 `<wire>` 与 `<comp>`，不动已有 Pin/Tunnel/
  Text/`<appear>`/`<main>`/`<options>`。
- **组件端口必须由导线引出**：Tunnel 直接压在门或触发器端口上不导通，必须
  `端口 ← 20px 导线 → 隧道`。
- **隧道必须落在导线端点上**：它只认导线端点；导线穿过某个隧道点时也会连上，这是短接的
  主要来源。

`<wire from="(x,y)" to="(x,y)"/>` 只能水平或垂直，端点落在组件端口上。同 `label` 的 Tunnel
电气等价，无需画线。坐标取 10 的倍数；引脚与隧道 label 与题目完全一致（区分大小写）。

### 第 5 步：验证

按电路类型选路，不要混用：

| 电路类型 | 验证手段 | 命令 |
|---|---|---|
| 单比特组合逻辑（AND/OR/NOT 等） | 门级仿真对拍真值表 | `python scripts/validate.py <生成.circ> --task lab1.3` |
| 多比特组合（总线、选择器、子电路实例） | 真实引擎逐行 `snap` | `python scripts/check_vectors.py scripts/vectors/lab4.json --dir <已完成目录/myshixun>` |
| 晶体管级（含传输门） | 本地 GUI 人工核对 | 见下节 |
| 时序电路（D 触发器 / Register / Counter / 时钟） | 真实引擎逐拍对拍 | 见 `references/timing-verification.md` |

门级仿真器只认单比特门、Pin、Tunnel 与常量；遇到 Splitter、多路选择器、子电路实例会报
「不支持的组件」，这类电路走第二条路。`snap` 输出十六进制且不补前导零，比对时按整数比。

`validate.py` 返回码：`0`=全对、`1`=有错、`2`=无法自动仿真；自定义真值表用
`--table-file truth.json`。`check_vectors.py` 返回码：`0`=全对、`1`=有错、`2`=缺电路目录或
文件。

执行顺序按类型分两条，不要合并：

- 组合逻辑：`采集期望值 → 生成 → 结构自检 → 功能对拍 → 全量回归`
- 时序电路：在上一行基础上插入**时序校准**（采样点与边沿方向，规程见
  `references/timing-verification.md` 第 3.5 节）

不要跳过结构自检直接跑功能：一个误短接会让几十行全部 `X`，把真正的逻辑错误淹没。

## 本地 Logisim-ITA 核对

晶体管级在 GUI 里核对，多比特与时序跑真实引擎。用环境变量指路，不把本机路径写进脚本：

| 变量 | 含义 | 缺省 |
|---|---|---|
| `LOGISIM_JAVA` | java 可执行文件 | PATH 中的 `java` |
| `LOGISIM_JAR` | `Logisim-ITA.jar` 路径 | `Logisim-ITA-2.16.2.0/Logisim-ITA.jar` |
| `LOGISIM_TOOLS` | `CircRun` 等驱动的编译输出目录 | `tools` |

`tools/` 不进仓库（`.gitignore` 已忽略），首次使用先编译一次：

```bash
javac -encoding UTF-8 -cp "$LOGISIM_JAR" -d "$LOGISIM_TOOLS" \
      scripts/CircRun.java scripts/Conn.java scripts/Dump.java
```

GUI 核对：`"${LOGISIM_JAVA:-java}" -jar "$LOGISIM_JAR"` → File → Open 加载 `.circ` → 用 Poke
点输入引脚 → 观察输出是否符合真值表 → 确认无红色错误标记（悬空/短路）。Java 路径不确定时用
`where java`（Windows）或 `command -v java` 定位。

## 示例入口

完整例子在 references 里，不要重写：

| 想看的场景 | 打开 | 能学到什么 |
|---|---|---|
| 门级组合（2 选 1 选择器） | `references/exp1-tasks.md` 任务3 | 真值表、拓扑、坐标，配 `validate.py --task lab1.3` |
| 多比特 + 子电路（32 位桶形移位器） | `references/exp4-tasks.md` 任务4 | 三层选择、8 行向量，走 `check_vectors.py` |
| 时序电路（数字时钟） | `references/timing-verification.md` 第 8 节 | 逐拍对拍、采样点校准 |
| 跨文件依赖断链 | `references/platform-notes.md` 第 9 节 | `file#` 解析规则与修复顺序 |

## 资源

- `references/circ-format.md` —— `.circ` 语法大全（XML 结构、lib 编号、组件属性、端口规则、
  生成铁律）。**生成电路前必读**。
- `references/components.md` —— 组件端口坐标实测表（门、D 触发器、Register、Adder、
  Multiplexer 按选择端分档、Splitter），新增组件前先查。
- `references/timing-verification.md` —— 时序电路测试与验收规程（期望值固化、结构自检、
  功能对拍、时序校准、验收标准、异常对照表、数字时钟参考实现）。
- `references/platform-notes.md` —— 头歌评测机制、时钟约定、外部库引用、输出语义（`xx`/`0`/`E`）、
  文件传输通道、提交前自检清单。
- `references/exp1-tasks.md` —— 实验1 五个任务（逻辑、引脚、真值表、拓扑、坐标），兼作范例
  格式与回归来源。
- `references/exp4-tasks.md` —— 实验4 五关：加法器系列（`CLA4`/`Adder16`/`Adder32`）、32 位
  桶形移位器（5 级拓扑、三层选择、8 行向量）、32 位 ALU（ALUctr 全 16 种编码、11 行向量）、
  跨文件依赖处置、题面勘误。
- `references/exp5-tasks.md` —— 实验5 五关：ROM 三点硬事实与 ASCII 点阵、MemOp 与
  `SEL`/`AlignErr`、4 片 RAM 接法、32 位域读回、**写=0 / 读=数据 / 非法=xx 的三态输出**、
  6 条「读数恒 `xx` / 写不进」定位表。
- `references/exp6-tasks.md` —— 实验6 五关：控制器 3 入 9 出（共 12 引脚）、整机 9 引脚与
  `Halt`/`Cycles` 协议、`clk` 悬空与数据镜像两条硬前提。
- `references/verification-log.md` —— 实验5/6 验证台账（索引 + 十节过程记录）：逐任务方法、
  平台比对规则、6.1 真值表节选、各关「为什么这样验」。

脚本按验证路径分两组：

- **纯 Python**：`scripts/circ_parser.py`（解析 `.circ` 为 JSON）、`scripts/circ_simulator.py`
  （门级仿真）、`scripts/validate.py`（真值表对拍，内置实验1）、`scripts/selftest.py`
  （解析 → 生成 → 仿真 → 对拍全链路自检，改脚本后先跑它）。
- **真实引擎**：`scripts/CircRun.java`（无头驱动，支持 `set / snap / clk / clkrise`）、
  `scripts/runner.py`（`run(circ, circuit, cmds)` 返回逐行快照）、`scripts/circlib.py`
  （`.circ` 文本生成库，带坐标冲突检查）、`scripts/Conn.java`（列悬空端点）、
  `scripts/Dump.java`（打印实际端口坐标）、`scripts/ErrLoad.java`（捕获加载错误文案）、
  `scripts/check_vectors.py` + `scripts/vectors/*.json`（逐行向量回归，目前有 `lab4.json`）。

## 边界与停手

满足任一条就停下问人，不要自行补设定：

- **模板被改过**：引脚、隧道 label、`<main>`、`<appear>` 与题面或平台原件不一致。
- **题面与向量冲突**：以测试向量为准，并在交付说明里写明分歧（实验4 的「算术左移」实为
  循环左移就属此类）。
- **跨实验 `file#` 引用缺文件**：先按 `references/platform-notes.md` 第 9 节诊断，不要跨目录
  拷贝碰运气。
- **单文件超过 200 KB**：分段传输并用 md5 对账；上传成功不代表内容正确。
- **不适用**：Verilog / Vivado 仿真、修改 Logisim-ITA 自身 Java 源码、与 `.circ` 无关的纯
  理论推导。

## 扩展新实验任务

1. 在对应 `references/expN-tasks.md` 按同样格式追加（逻辑、引脚、真值表、约束、拓扑）；新
   实验另建文件（如 `exp4-tasks.md`），并在「资源」登记。
2. 单比特组合任务才在 `scripts/validate.py` 的 `BUILTIN` 注册真值表函数；多比特与时序任务
   把向量写进 `expN-tasks.md`，并登记到 `scripts/vectors/labN.json`。
3. 新组件先用 `Dump` 量端口坐标，补进 `references/components.md`，再写生成代码。
4. **时序电路一律按 `references/timing-verification.md` 走三步**：结构自检 → 功能对拍 →
   时序校准。
5. 生成脚本（`build_labNM.py`）属工作脚本，不入库；入库的是向量文件与 `check_vectors.py`
   入口，期望值写在向量里，不要为过测试把常数烧进逻辑。
6. 平台差异（版本、外部库、采样约定）发现一次就回写 `references/platform-notes.md`。
