# 扩展新实验任务

新关卡或新实验做完之后的入库流程。生成电路本身的做法见 `../SKILL.md` 与 `circ-format.md`；
这里只管「做完怎么登记、怎么留下可回归的凭据」。

## 六步

1. **知识库**：在对应 `references/expN-tasks.md` 按同样格式追加（逻辑、引脚、真值表、约束、
   拓扑）；新实验另建文件（如 `exp4-tasks.md`），并在 `SKILL.md` 的「资源」一节登记。
2. **向量**：单比特组合任务才在 `scripts/validate.py` 的 `BUILTIN` 注册真值表函数；多比特与
   时序任务把向量写进 `expN-tasks.md` 的向量表，并登记到 `scripts/vectors/labN.json`。
3. **端口**：新组件先用 `Dump` 量实际坐标，补进 `components.md`，再写生成代码。
4. **验证**：时序电路一律按 `timing-verification.md` 走三步——结构自检 → 功能对拍 → 时序校准。
5. **脚本**：生成脚本（`build_labNM.py`）属工作脚本，不入库；入库的是向量文件与
   `check_vectors.py` 入口。期望值写在向量里，不要为过测试把常数烧进逻辑。
6. **平台差异**：版本、外部库、采样约定发现一次就回写 `platform-notes.md`，不要每次重试。

## 入库检查清单

- [ ] `SKILL.md` 的「资源」里有新文件
- [ ] `python scripts/check_vectors.py scripts/vectors/labN.json --dir <目录>` 能跑通，
      或在该实验文档里写明「未验证 / 已验证范围」
- [ ] 新组件的端口坐标已补进 `components.md`
- [ ] `python scripts/selftest.py` 仍输出 `SELFTEST: ALL PASS`
- [ ] commit 里没有 `.circ` 成品与生成脚本
