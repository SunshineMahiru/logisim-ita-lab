# 组件端口坐标（实测）

坐标一律相对组件的 `loc`（`<comp loc="(x,y)">`）。门与触发器的默认朝向为 `facing=east`，
此时 `loc` 就是输出端。**新增组件前先 `java -cp "$CP" Dump <file.circ> [电路名]` 量一遍，
不要凭记忆推坐标。**

| 组件 | 端口坐标（相对 `loc`） | lib |
|---|---|---|
| NOT / Buffer | 入 `(-20,0)`；出 `(0,0)` | 1 |
| AND / OR | 入 `(-30,±10)`；出 `(0,0)` | 1 |
| NAND / NOR / XOR | 入 `(-40,±10)`；XNOR 为 `(-50,±10)` | 1 |
| n 输入门 | 奇数 n 居中步长 10；偶数 n **跳过 0**（n=4 → `-20,-10,+10,+20`） | 1 |
| Transistor | PMOS 为默认；`type="n"` 为 NMOS；传输门用 `gate="br"` | 0 |
| Splitter | 主干 `(0,0)`、第 i 个扇出 `(+20, -10×fanout + 10×i)` | 0 |
| Constant / Power / Ground | 输出端在 `loc`；Power 恒 1、Ground 恒 0 | 0 |
| D Flip-Flop | `Q(0,0)`、`~Q(0,40)`、`CLK(-60,0)`、`D(-60,40)`、`SET(-30,-20)`、`CLR(-30,60)`（CLR/SET **高有效**） | 5 |
| Register | `Q(0,0)`、`D(-30,0)`、`CLK(-20,20)`、`CLR(-10,20)`、`GATE(-30,10)`、`EN(-30,-10)`、`SET(-10,-20)` | 5 |
| Adder | `X(-40,-10)`、`Y(-40,10)`、`F(0,0)`、`Cin(-20,-20)`、`Cout(-20,20)` | 4 |
| Multiplexer(sel=1) | 数据 `(-30,-10…+10)`、选择 `(-20,+20)`、使能 `(-10,+20)`、出 `(0,0)` | 3 |
| Multiplexer(sel=2) | 数据 `(-40,-20…+10)`、选择 `(-20,+20)`、使能 `(-10,+20)`、出 `(0,0)` | 3 |
| Multiplexer(sel=3) | 数据 `(-40,-40…+30)`、选择 `(-20,+40)`、使能 `(-10,+40)`、出 `(0,0)` | 3 |
| Multiplexer(sel=4) | 数据 `(-40,-80…+70)`、选择 `(-20,+80)`、使能 `(-10,+80)`、出 `(0,0)` | 3 |
| Multiplexer(sel=5) | 数据 `(-40,-160…+150)`、选择 `(-20,+160)`、使能 `(-10,+160)`、出 `(0,0)` | 3 |
| Demultiplexer | 出 `(+40, -160…+150)`、选择 `(+20,+160)`、使能 `(+10,+160)`、入 `(0,0)` | 3 |

数据端个数是 `2^sel`，最上一个数据端的 `y = -10 × 2^(sel-1)`、向下步长 10；选择与使能端
位于最后一个数据端的下一格（再 +10）。以上五行用 `Dump` 对 `width=32` 的实例实测，
`select` 取 1–5；只改宽度不改这组相对坐标。

## 三条实测注意事项

1. **`Register` 的 `GATE` 才是写使能**。`EN` 拉低会让 `Q` 变成 unknown，不能当写使能用。
2. **`Register` 的 `EN`/`CLR`/`SET` 三个脚全部悬空**，只接 `CLK` 与 `GATE`，实测有效；
   让它们被常量直接接住，读出会是 `0xFFFFFFFF`。
3. **D 触发器的 `trigger` 要以该关实测为准**。实验1、2 的模板用 `falling` 且通过；实验3 的
   3.1、3.5 必须用 `rising`（用 falling 会丢首拍）。同一电路里改过某一位的 `trigger`
   （`high`/`low` 电平敏感）会造成「某一位总是错、其余位对」。详见 `platform-notes.md` 第 2 节。

## 多输入门的输入位置

输入数 n 决定端口的 y 相对位置：奇数 n 围绕 `loc.y` 居中、步长 10；偶数 n 跳过 0，
向上向下对称展开。`<a name="inputs" val="3"/>` 显式写输入数，省略时默认 2。

## 组件库编号速查

| lib | desc | 常用组件 |
|---|---|---|
| 0 | #Wiring | Pin、Tunnel、Transistor、Power、Ground、Constant、Splitter |
| 1 | #Gates | NOT/AND/OR/NAND/NOR/XOR/XNOR/Buffer Gate |
| 2 | #TTL | 7400/7402/7404/7408/7432/7486 等 74 系列芯片 |
| 3 | #Plexers | Multiplexer、Demultiplexer、Decoder、Priority Encoder |
| 4 | #Arithmetic | Adder、Subtractor、Multiplier、Divider、Comparator、Shifter |
| 5 | #Memory | D/T/J-K/S-R Flip-Flop、Register、Counter、RAM、ROM |
| 6 | #I/O | Button、Switch、LED、Hex Digit Display、Digital Oscilloscope |
| 7 | #Base | Text、Poke Tool、Edit Tool（文字标注） |
| 8 | 子电路文件 | `<lib desc="file#x.circ" name="8"/>` 引用同目录的另一个 `.circ` |

完整对照与 `<lib>` 块的语义见 `circ-format.md` 第 4 节。注意 `<lib>` 块里只列了模板作者放进
工具栏的那几个工具，这不是对可用组件的限制——只要组件名是 Logisim 内置名称即可被识别；但为
评测稳妥，优先用 AND/OR/NOT 组合，除非题目明确要求其他门。

`Text` 属于 lib 7（见 `circ-format.md` 第 8 节），写生成代码时别按 lib 0 处理。

## 实验5 新增的组件事实

| 组件 | 端口（相对 `loc`） | 关键属性 |
|---|---|---|
| RAM | `Q(0,0)`、`A(-140,0)`、`D(-140,+20)`、`str(-110,+40)`、`sel(-90,+40)`、`CLK(-70,+40)`、`ld(-50,+40)`、`clr(-30,+40)` | **`bus="separate"`** 才有独立 D/Q；`Select="high"` 让 `sel` 高有效；`ld` 悬空即可 |
| ROM | `D(0,0)`、`A(-140,0)`、`sel(-90,+40)` | `contents` 必须元素文本；`sel` **低有效**；`addr/data: A D` |
| BitSelector | 出 `(0,0)`、入 `(-30,0)`、选择 `(-10,+10)`（5 位） | `width=32, group=1`，选择端给位号即取出该位 |
| Multiplier | `X(-40,-10)`、`Y(-40,+10)`、`F(0,0)`、`Cin(-20,-20)`(32 位)、`Cout(-20,+20)` | 常量乘法可用来“移位拼字节” |
| Adder | `X(-40,-10)`、`Y(-40,+10)`、`F(0,0)`、`Cin(-20,-20)`(1 位)、`Cout(-20,+20)` | `Cin` 接 0 常量 |

### Splitter 的两个坑（实验5 撞出来的）

1. **`bit` 属性是“每个输入位属于哪个扇出”**，不是恒等映射。32 位分 4 个字节要写
   `bit0..bit7=0`、`bit8..15=1`、`bit16..23=2`、`bit24..31=3`；写成 `bit0=0,bit1=1,…` 会让
   分线器输出未定义。
2. **不要用它做“合并”**（扇出当输入、主干当输出）。该环境下扇出端会被主干反向驱动，
   与源冲突，整条网络变 `xx`。需要拼总线时改用 `Multiplier + Adder`（见 `exp5-tasks.md` §2.6）。
3. `appear="right"` 会把端口翻到另一侧，加在已有接线的分线器上会让 stub 全部脱开——排错时
   别把它当“修复方向”的开关。
