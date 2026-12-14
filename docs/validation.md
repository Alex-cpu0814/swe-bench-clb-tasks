# CLB 验证结果

## 当前 66 题全量验收总览（2026-12-08）

当前主仓库收录 **66** 条跨语言（Python–C / Java–C）软件修复任务（Python–C 上游测试 49 题、Java–C 作者测试 11 题、Java–C 上游测试 6 题），所有任务的 `task.yaml` 均已对齐 SWE-bench 5.0.2 官方 9 字段标准 YAML 格式，且 66/66 对应 Docker Hub v2 镜像（`yutu0814/sweb.eval.x86_64.<instance_id>:latest`）已全部在线核验通过：

- `swebench dataset check`：通过，校验对象为 `prepare_dataset.py` 生成的任务副本。副本使用 SWE-bench 官方检查器要求的 `swebench/` 本地镜像名。
- `dockerfile-gen --check`：通过（`Checked 66 tasks, 0 files differ.`）
- `prepare_dataset.py --for-publish`：导出 `test.parquet` 共 66 行，精确包含官方 14 列

`ninia__jep-79` 的正式评分包含 1 项 F2P，P2P 有意留空。依赖相同启动路径的上游测试在 Base 上无法稳定通过，因此未纳入 P2P。下文的 130 项回归通过属于早期 Gold 镜像的历史验收。

### 近期新增与补齐镜像双验证记录（SWE-bench 5.0.2）

| instance_id | 仓库 | Gold 验证 | Base 验证 |
| --- | --- | --- | --- |
| `pygobject__pycairo-11` | `pygobject/pycairo` | PASS（F2P 2/2, P2P 4/4） | FAIL（F2P 0/2, P2P 4/4） |
| `bcdev__jpy-64` | `bcdev/jpy` | PASS（F2P 1/1, P2P 1/1） | FAIL（F2P 0/1, P2P 1/1） |
| `mseifert04__iteration_utilities-157` | `MSeifert04/iteration_utilities` | PASS（F2P 2/2, P2P 3/3） | FAIL（F2P 0/2, P2P 3/3） |
| `mseifert04__iteration_utilities-176` | `MSeifert04/iteration_utilities` | PASS（F2P 5/5, P2P 3/3） | FAIL（F2P 0/5, P2P 3/3） |
| `mseifert04__iteration_utilities-192` | `MSeifert04/iteration_utilities` | PASS（F2P 2/2, P2P 3/3） | FAIL（F2P 0/2, P2P 3/3） |
| `mseifert04__iteration_utilities-198` | `MSeifert04/iteration_utilities` | PASS（F2P 23/23, P2P 3/3） | FAIL（F2P 0/23, P2P 3/3） |
| `mseifert04__iteration_utilities-200` | `MSeifert04/iteration_utilities` | PASS（F2P 7/7, P2P 3/3） | FAIL（F2P 0/7, P2P 3/3） |
| `sergey-dryabzhinsky__python-zstd-26` | `sergey-dryabzhinsky/python-zstd` | PASS（F2P 1/1, P2P 4/4） | FAIL（F2P 0/1, P2P 4/4） |
| `sergey-dryabzhinsky__python-zstd-96` | `sergey-dryabzhinsky/python-zstd` | PASS（F2P 1/1, P2P 3/3） | FAIL（F2P 0/1, P2P 3/3） |
| `lwjgl__lwjgl3-496` | `LWJGL/lwjgl3` | PASS（F2P 1/1, P2P 2/2） | FAIL（F2P 0/1, P2P 2/2） |
| `lwjgl__lwjgl3-673` | `LWJGL/lwjgl3` | PASS（F2P 2/2, P2P 1/1） | FAIL（F2P 0/2, P2P 1/1） |

## junixsocket Issue #90 读写任务重命名（2026-12-14）

为区分同一 [Issue #90](https://github.com/kohlschutter/junixsocket/issues/90) 下的读、写超时修复，实例编号与当前镜像名称同步更新：

| 旧实例编号 | 新实例编号 | 当前 Docker Hub 镜像 |
| --- | --- | --- |
| `kohlschutter__junixsocket-case161-90` | `kohlschutter__junixsocket-read-90` | `yutu0814/sweb.eval.x86_64.kohlschutter_1776_junixsocket-read-90:latest` |
| `kohlschutter__junixsocket-case160-90` | `kohlschutter__junixsocket-write-90` | `yutu0814/sweb.eval.x86_64.kohlschutter_1776_junixsocket-write-90:latest` |

`read`、`write` 表示目标修复路径，`90` 保留上游 Issue 编号。任务目录、元数据、Dockerfile 生成配置、任务索引和实例映射表使用新编号。Base、题面、参考补丁、评分测试和评估脚本逐字节保持一致。下文历史验收和历史实验保留其原编号。

两个新镜像名称已发布到 Docker Hub，保持原镜像内容。`read-90` 的索引摘要为 `sha256:8682b90df8a0de93fb2620cf85ae10f18799c4a4e1af5a73bb5dde8c022a782f`，`linux/amd64` 清单摘要为 `sha256:03c71427fe295b5e6fe5ef11211b97b392fefb9af8afd7589ddcf7308eef25d6`；`write-90` 的索引摘要为 `sha256:4e2e29cb29f09d0608e426ce7de4376633be358f79aa3d8ea4c8aff8b442c9b7`，`linux/amd64` 清单摘要为 `sha256:27cad55c45ea2b0776c0159574b53c5c8b523388cb46bf278a8512acb983de8f`。旧镜像名称继续保留供历史实验使用。

生成检查通过（`Checked 66 tasks, 0 files differ.`），全量导出仍为 66 行、官方 14 列，使用新实例编号及镜像名称。题面来源文档中的两个实例名称同步更新。核验记录位于 `scratch/junixsocket-read-write-rename-20261214/`。

两个新名称均已实际拉取并核对为 `linux/amd64`，摘要与上述远端记录一致。使用 SWE-bench 5.0.2 按新 ID 重跑 Base/Gold：每题的 1 项 F2P 在 Base 失败、在 Gold 通过，1 项 P2P 在两种对照均通过，四次评测均无基础设施错误。运行 ID 为 `junixsocket-{read,write}-90-{base,gold}-20261214`，逐项结果保存于同目录的 `controls.json`。

## NumPy #11684 题面补充上游澄清（2026-12-14）

`numpy__numpy-11684` 保留 [Issue #7165](https://github.com/numpy/numpy/issues/7165) 的原标题和完整正文，并追加 mattip 于 2018-10-10 14:29:52 UTC 发布的[上游澄清评论](https://github.com/numpy/numpy/issues/7165#issuecomment-428594653)全文，标明来源链接、作者和日期。原文快照获取于 2026-12-14。
原报告希望空列表返回空结果；上游澄清指出，空列表经 `np.asarray` 转为浮点数组，不应作为索引，修复目标是改善空输入及浮点输入的报错信息。这与目标测试中空列表、空元组抛出 `TypeError`、空整型数组仍返回空结果的要求一致。

该评论晚于 PR #11684 首个提交的 author date（2018-08-07 20:04:12 UTC），不符合 SWE-bench 官方 `hints_text` 的评论采集截止规则。本次采用人工补充上游需求澄清的规则，将评论放入 `problem_statement`，`hints_text` 保持为空。实例编号、Base、参考补丁、评分测试和镜像名称均未更改。旧题面对应的模型实验应按原快照解释。

已核对原 Issue 标题和正文、追加评论与上游快照一致，六个评分及环境文件与修改前逐字节一致。本题通过 SWE-bench 官方任务检查和 14 列 Parquet 导出，导出的题面含完整补充说明，`hints_text` 为空。核验记录见 `scratch/numpy-11684-prompt-review-20261214/update-verification.json`。

## JEP 提交题面与实例编号更新（2026-12-14）

原 `ninia__jep-9` 改为 `ninia__jep-d2ab3f0343a5`，题面采用 [参考提交](https://github.com/ninia/jep/commit/d2ab3f0343a518948ee44f09279e7ccf6922b856) 的原标题和完整提交说明，原文快照获取于 2026-12-14。提交时间为 2015-04-27。
原 PR #9 关联有误：该 PR 在 2015-01-28 关闭且未合并，其提交清单不含本任务参考提交。GitHub 对参考提交的关联 PR 查询返回空列表。提交说明中提到 Issue #11，涉及撤回一项整数/布尔重载兼容性修改。
本任务五项 F2P 检查异常映射及导入失败行为，属于参考提交的部分改动范围。题面保留其余改动和 `Change-Id` 等上游原文，来源类型标记为 commit。旧 ID 到新 ID 的对应关系记录在此，新任务索引和映射表使用提交链接。旧题面对应的模型实验应按原快照解释。

使用 SWE-bench 5.0.2 以新 ID 重跑对照，五项 F2P 在 Base 全部失败、Gold 全部通过，69 项 P2P 在两种对照均通过，无基础设施错误。运行 ID 为 `jep-commit-{base,gold}-20261214`。

## Pygame #804 题面来源更新（2026-12-14）

`pygame__pygame-804` 的题面采用 [PR #804](https://github.com/pygame/pygame/pull/804) 的原标题和完整正文，原文快照获取于 2026-12-14，GitHub 返回的正文最后更新时间为 2019-02-11。PR 合并提交为 `20ff3f8e021d207b6053dd98eadf606c1eb8f451`，与任务参考修复记录一致。
原文列出空事件队列的 `event.peek()` 返回值和 SDL2 下 `event.get(type)` 两个问题，分别对应本任务的 `test_peek_empty` 与 `test_get_type` 目标测试。旧题面对应的模型实验应按原快照解释。

## NumPy #16351 题面来源更新（2026-12-14）

`numpy__numpy-16351` 的题面采用 [PR #16351](https://github.com/numpy/numpy/pull/16351) 的原标题和完整正文，原文快照获取于 2026-12-14，GitHub 返回的正文最后更新时间为 2020-05-27。
该 PR 包含两项泄漏修复。当前任务对应其中的数组分配失败路径引用计数泄漏，参考提交为 `a9652077be95f83f56c9b77e7ad1ed7710516626`，已核对出现在 PR 提交清单中。PR 合并提交为 `e4894aef5c93c845081388818a2eb4264c5e1d72`。原正文还讨论指定 `shape` 时 `empty_like` 的另一项泄漏，因此题面范围比本任务的目标测试更宽。旧题面对应的模型实验应按原快照解释。

## NumPy #16276 题面来源更新（2026-12-14）

`numpy__numpy-16276` 的题面采用 [PR #16276](https://github.com/numpy/numpy/pull/16276) 的标题和正文，原文快照获取于 2026-12-14，GitHub 返回的正文最后更新时间为 2020-05-18。PR 合并提交为 `8cb86fd7b454b40c7b822146d5e26c55fdc183ec`，与任务参考修复记录一致。
正文列出六种受影响操作，说明零维 `out` 被转换为标量后导致后续调用失败，并提供调用示例。旧题面对应的模型实验应按原快照解释。

## NumPy #15164 题面来源更新（2026-12-14）

`numpy__numpy-15164` 的题面采用 [PR #15164](https://github.com/numpy/numpy/pull/15164) 的标题和正文，原文快照获取于 2026-12-14，GitHub 返回的正文最后更新时间为 2020-01-06。PR 合并提交为 `21e796e159dd4865a265b94a044ddb144e4e0af1`，与任务参考修复记录一致。
正文包含 `searchsorted(v=...)` 的复现、文档与实际行为的差异，以及将参数名从 `keys` 改为 `v` 的上游修复说明。旧题面对应的模型实验应按原快照解释。

## NumPy #14585 题面来源更新（2026-12-14）

`numpy__numpy-14585` 的题面采用 [PR #14585](https://github.com/numpy/numpy/pull/14585) 的标题和正文，原文快照获取于 2026-12-14，GitHub 返回的正文最后更新时间为 2019-09-25。PR 合并提交为 `3d31770c61ea2412267c233d38ccc33d5d3a0610`，与任务参考修复记录一致。
原文中的输入边界表述一并保留。目标测试区分两种情况：目标形状包含零长度维度时，非空索引应抛出 `ValueError`，空索引应返回空结果。正文对输入是否为空的措辞与这一测试契约存在差异。旧题面对应的模型实验应按原快照解释。

## NumPy #12805 题面来源更新（2026-12-14）

`numpy__numpy-12805` 的题面采用 [PR #12805](https://github.com/numpy/numpy/pull/12805) 的标题和正文，原文快照获取于 2026-12-14。GitHub 返回的正文最后更新时间为 2019-05-20。PR 的合并提交为 `2b05f3e38431842ff06df9b2958d22c5a0588767`，与任务的参考修复记录一致。
该题面属于上游 PR 描述，包含 `dtype` 引用所有权、重复释放及修复前后测试结果等上游原文信息。旧题面对应的模型实验应按原快照解释，后续实验使用这次更新后的题面。

## Python-zstd 题面与实例编号更新（2026-12-14）

原 `sergey-dryabzhinsky__python-zstd-26` 改为 `sergey-dryabzhinsky__python-zstd-24`，题面使用 [Issue #24](https://github.com/sergey-dryabzhinsky/python-zstd/issues/24) 的标题和正文，参考修复仍来自 [PR #26](https://github.com/sergey-dryabzhinsky/python-zstd/pull/26)。
原 `sergey-dryabzhinsky__python-zstd-96` 改为 `sergey-dryabzhinsky__python-zstd-94`，题面使用 [Issue #94](https://github.com/sergey-dryabzhinsky/python-zstd/issues/94) 的标题和正文，参考修复仍来自 [PR #96](https://github.com/sergey-dryabzhinsky/python-zstd/pull/96)。
两题保留原 Base、参考补丁与评分测试。上表记录对应旧 ID 的原始验收。旧镜像名称供历史实验复现，新任务元数据使用 Issue 编号对应的镜像名称。

使用 SWE-bench 5.0.2 以新 ID 重跑对照。每题的 1 项 F2P 在 Base 失败、在 Gold 通过。#24 的 4 项 P2P 和 #94 的 3 项 P2P 在两种对照中均通过。运行 ID 为 `zstd-issue-{24,94}-{base,gold}-20261214`。

## SciPy #1269 原生 pytest 验收（2026-12-06）

任务的 Dockerfile、评估脚本接入公共模板，Dockerfile 一次安装最终测试工具版本，`FFLAGS` 只设置一次。`test.patch`、`gold.patch` 和三个测试标识均保持原样。使用 Python 3.8.20、NumPy 1.17.5、pytest 3.10.1、pytest-forked 1.6.0 及 GFortran 10.2.1。Fortran 编译参数包含历史代码所需的 `-fallow-argument-mismatch` 和共享扩展链接所需的 `-fPIC`。

SciPy 0.10 的 `setup.py build_ext --inplace -j 4` 自动将源码转换至 `build/py3k`。沿用原配方的兼容处理，仅从此生成副本的 `scipy/__init__.py` 删除新版 NumPy 已移除的 `PackageLoader` 加载段；受跟踪的基准源码保持干净。评估应用候选补丁后重新构建，再在生成目录通过原生 pytest 执行原始用例。进程隔离插件记录目标 C 扩展崩溃，无自编测试驱动或结果包装器。

| 对照 | SWE-bench run ID | F2P 通过 | P2P 通过 | 测试退出码 | 跳过 |
| --- | --- | --- | --- | --- | --- |
| Base | `scipy-1269-deps-clean-20261206-base` | 0/1 | 2/2 | 1 | 0 |
| Gold | `scipy-1269-deps-clean-20261206-gold` | 1/1 | 2/2 | 0 | 0 |

Base 的 `test_ticket_742` 因信号 11 崩溃，pytest 报告 FAILED；Gold 的相同用例通过。两组补丁均成功应用，无环境错误。验收镜像为 `linux/amd64`，ID 为 `sha256:4057770f865edf838cb2f49a8a74dd6b4664f4de18cf9bf6efd3325acaa130f0`。容器确认 Base 为 `bf05e8d3412e2d96ab6735b6935e2a65f2620c30`，工作区干净，ndimage 原生扩展从 `/testbed/build/py3k/scipy/ndimage/` 加载。输入哈希、逐项结果和工具版本见 `scratch/scipy-1269-template-alignment-20261206/validation.json`。已推送 DS：[提交 e489da9](https://github.com/Alex-cpu0814/clb-72-deepseek-v4-flash-0731/commit/e489da98aeba9069f208b02722779c753ff0d70e)。Docker Hub 的 `template-20261126` 已按标签、摘要及 `linux/amd64` 核验，原 `latest` 摘要保持不变。本题新旧本地镜像均已清理，发布记录见同目录 `dockerhub-publication.json` 和 `published.json`。

## SciPy #8822 原生 pytest 验收（2026-12-06）

任务的 Dockerfile、评估脚本接入公共模板，`test.patch`、`gold.patch`、测试标识均保持原样。镜像使用 Python 3.8.20、NumPy 1.17.5、pytest 3.10.1、pytest-env 0.6.2 和 pytest-xdist 1.27.0。pytest 版本保留旧项目使用的 `get_marker` 接口。GFortran 10 编译历史 ARPACK 所需的 `-fallow-argument-mismatch` 写入 `FFLAGS`，源码未作兼容修改。

评估先通过 `setup.py build_ext --inplace -j 4` 重编译当前源码，再运行原生 pytest 的单 worker 模式。Base 对十个零时间点的 `odeint` 调用触发 LSODA 的 apparent infinite loop 退出路径，Fortran 直接以 0 结束 Python 进程。pytest-xdist 将工作进程的意外退出记录为目标用例失败。日志只去除 worker 前缀，以便现有 `parse_log_pytest_v2` 读取真实结果；`pipefail` 保留 pytest 退出码。

| 对照 | SWE-bench run ID | F2P 通过 | P2P 通过 | 测试退出码 | 跳过 |
| --- | --- | --- | --- | --- | --- |
| Base | `scipy-8822-xdist-20261206-base` | 0/1 | 2/2 | 1 | 0 |
| Gold | `scipy-8822-xdist-20261206-gold` | 1/1 | 2/2 | 0 | 0 |

镜像为 `linux/amd64`，验收 ID 为 `sha256:129a35380e29655aba4a0e90e69d5e82538afaf10b6dd4adad7766eb91467814`。启动后核对 Base `9529e47630be8f2345fd3d54302f248ce309d8cd`、干净工作区及 `_odepack` 从 `/testbed/scipy/integrate/` 加载。逐项报告、输入哈希和工具版本保存于 `scratch/scipy-8822-template-alignment-20261206/validation.json`，镜像发布记录见同目录 `dockerhub-publication.json`。

Docker Hub 的 `template-20261126` 已通过 registry 摘要、按摘要拉取和 `linux/amd64` 核验，摘要为上述验收 ID。原 `latest` 摘要 `sha256:8ab77dfd0790b2d07c1b2097250952c2f67a80472c9bf627ef12511b7a8dc3ed` 保留。本地验收镜像已清理。已推送 DS：[提交 629c321](https://github.com/Alex-cpu0814/clb-72-deepseek-v4-flash-0731/commit/629c3210d9032ebae479fa1bca45adcbc7c995e7)。

## LWJGL #87 原生 Ant/TestNG 验收（2026-12-04）

本地镜像 `yutu0814/sweb.eval.x86_64.lwjgl_1776_lwjgl3-87:template-20261204` 为 `linux/amd64`，镜像 ID 为 `sha256:0dc86765ccd3f91bb5c120e694d0f8f0dd0ca465fa0c8684af1ad6680a248d25`，Docker 显示体积约 870 MB。使用固定摘要的 JDK 8 基础镜像、Apache Ant 1.10.12、TestNG 6.8.21 和 Base 指定的 Kotlin 0.13.1513。依赖版本和下载校验值写入配方；移除旧的 Python 包装器和手工编译探测逻辑。

补丁只新增 `modules/core/src/test/java/org/lwjgl/system/DebugAllocatorTest.java`，保留 `testFreeNull` 与 `testAlignedFreeNull` 两项 F2P，使用项目真实 DebugAllocator 并检查已有分配记录不被空指针释放影响。P2P 为 Base 已有且未被 Gold 或测试补丁修改的 `MemoryUtilTest::testAddress` 和 `APIBufferTest::testAlignment`。Ant `all` 完成真实模板生成、Java/JNI 编译、测试编译和 TestNG 执行；评估脚本在前后恢复 P2P 源文件，并清理新增测试文件。

| 对照 | SWE-bench run ID | F2P 通过 | P2P 通过 | 测试退出码 | 跳过 |
| --- | --- | --- | --- | --- | --- |
| Base | `lwjgl3-87-testng-20261204-base` | 0/2 | 2/2 | 1 | 0 |
| Gold | `lwjgl3-87-testng-20261204-gold` | 2/2 | 2/2 | 0 | 0 |

另在断网容器中运行相同 Base 评估脚本，读取 TestNG XML 确认两个失败均来自 `MemoryManage$DebugAllocator.untrack`，异常为 `IllegalStateException: The memory address specified is not being tracked`。生成一致性检查覆盖 #87、#115、#418、#496、#673，均无差异。

已上传 [Docker Hub](https://hub.docker.com/r/yutu0814/sweb.eval.x86_64.lwjgl_1776_lwjgl3-87/tags) 的 `template-20261204` 和 `latest`。两个标签的索引摘要均为 `sha256:0dc86765ccd3f91bb5c120e694d0f8f0dd0ca465fa0c8684af1ad6680a248d25`，`linux/amd64` 清单摘要为 `sha256:a01a0b152dc3da79d85b0b6161bdec292752f9a3d681953fcb0a35a6ce44e621`。远端摘要和按摘要拉取均已核验，随后删除本题本地镜像并确认不存在；未执行全局缓存清理。

`task.yaml` 的 `image` 和 `rebuilt_image` 均指向标准仓库的 `latest`。Dockerfile、eval.sh、test.patch、tests.json、task.yaml 和验收说明已推送 DS，提交为 [9126562](https://github.com/Alex-cpu0814/clb-72-deepseek-v4-flash-0731/commit/912656264155811b85a33788d0e476027d641d3e)，已核对远端 main 包含该提交。本地报告、最终输入校验值、P2P 来源、Base 异常详情及发布清理记录保存在 `scratch/lwjgl3-87-testng-20261204/`。

## LWJGL #115 原生 Ant/TestNG 验收（2026-12-04）

使用 `linux/amd64` 本地镜像 `yutu0814/sweb.eval.x86_64.lwjgl_1776_lwjgl3-115:template-20261204`，镜像 ID 为 `sha256:74a84ccb82da3a336b9c6c30eebb50336d871d7a22d6c2d8ad86e43ef87229dd`，Docker 显示体积约 870 MB。镜像内 Base 为 `1fa5a394949cad836a104d8e5093f734d26ff8e1`，工作区干净。工具为 Temurin 8u502、Apache Ant 1.10.12、GCC 11.4.0、Kotlin 1.0.0-beta-1103 和 TestNG 6.8.21。

项目原生 `ant -noinput -propertyfile /opt/clb/lwjgl-pointer.properties all` 完成模板生成、真实 Java/JNI 编译、测试编译和 TestNG 执行。新增 F2P 使用项目自定义分配器接口，在独立 JVM 中记录初始化期间的 Pointer 字段；P2P 为 Base 已有的 `MemoryUtilTest::testAddress` 和 `APIBufferTest::testAlignment`，两份源文件均未被 Gold 或测试补丁修改。

| 对照 | SWE-bench run ID | F2P 通过 | P2P 通过 | 测试退出码 | 跳过 |
| --- | --- | --- | --- | --- | --- |
| Base | `lwjgl3-115-testng-20261204-r2-base` | 0/1 | 2/2 | 1 | 0 |
| Gold | `lwjgl3-115-testng-20261204-r2-gold` | 1/1 | 2/2 | 0 | 0 |

另用断网容器运行相同 Base 评估脚本并读取 TestNG XML，确认唯一失败来自 `Pointer size during allocator initialization expected [8] but found [0]`；未出现超时或 `UnsupportedOperationException`。旧版 TestNG 的 Ant 任务会在测试失败时显示 `BUILD SUCCESSFUL`，评估脚本根据 XML 结果返回失败，SWE-bench 在测试输出结束标记处正确记录退出码 1。

验收期间补齐 JNI 编译缺少的 `libc6-dev`；历史 Kotlin 编译器改从 JetBrains 官方 GitHub 的相同版本发行包下载，并固定 SHA256 `7636819143d5c7332f5fa5c29c1b7701c861ae6541e02a1ccae10af6ac90c980`。测试补丁、测试清单和评估脚本与用户审阅时逐字节一致。生成一致性检查覆盖 #115、#418、#496 和 #673，均无差异。

已上传 [Docker Hub](https://hub.docker.com/r/yutu0814/sweb.eval.x86_64.lwjgl_1776_lwjgl3-115/tags) 的 `template-20261204` 和 `latest`，两个标签的索引摘要均为 `sha256:74a84ccb82da3a336b9c6c30eebb50336d871d7a22d6c2d8ad86e43ef87229dd`，`linux/amd64` 清单摘要为 `sha256:84cadad02f0cf25fc61550a9809f1609e0e1e04628e8b585c5d348cef0b0e547`。远端摘要和按摘要拉取均已核验，随后删除本题本地镜像并确认不存在；未执行全局缓存清理。

任务元数据的 `image` 与 `rebuilt_image` 均指向标准仓库的 `latest`。Dockerfile、eval.sh、test.patch、tests.json、task.yaml 和验收说明已推送 DS，提交为 [b4cb153](https://github.com/Alex-cpu0814/clb-72-deepseek-v4-flash-0731/commit/b4cb153c203aa094b01acca732ccd79d93382639)，并已核对远端 main 包含该提交。本地报告、输入校验值、P2P 来源、Base 失败详情和发布清理记录保存在 `scratch/lwjgl3-115-testng-20261204/`。

## LWJGL #418 精简工具链与镜像发布（2026-12-03）

镜像直接使用固定摘要的 Temurin JDK 8 基础镜像和校验 SHA256 的 Apache Ant 1.10.12 发行包，移除共享工具链中多余的 JDK 11、Clang 和 libffi 开发包。保留 GCC 11 和本题原生编译依赖。Docker 显示的镜像占用由 2.17 GB 降至 1.06 GB，约减少 51%；这是镜像占用对比，不代表虚拟磁盘立即回收了相同空间。

原项目的 Ant `all` 目标生成并编译当前 Java/JNI 源码、编译测试并通过 TestNG 执行测试。新增回调测试是一项 F2P；两项 P2P 来自 Base 已有的 `MemoryUtilTest::testAddress` 和 `DynCallTest::testDynCall`，其源文件未被 Gold 或测试补丁修改。

| 对照 | SWE-bench run ID | F2P 通过 | P2P 通过 | 测试退出码 | 跳过 |
| --- | --- | --- | --- | --- | --- |
| Base | `lwjgl3-418-slim-20261203-base` | 0/1 | 2/2 | 1 | 0 |
| Gold | `lwjgl3-418-slim-20261203-gold` | 1/1 | 2/2 | 0 | 0 |

已上传 [Docker Hub](https://hub.docker.com/r/yutu0814/sweb.eval.x86_64.lwjgl_1776_lwjgl3-418/tags) 的 `template-20261203` 和 `latest`。两个标签均指向索引摘要 `sha256:8da8dba3fa8f28f57b250dd07ca1d16dea70e85f1ce040d4337593f7d2e170ba`；`linux/amd64` 清单摘要为 `sha256:fc1b1bc40500823c567b2410d084083f9c9aabe78628c81d4b7da310a7dd1c5d`。已从远端查询并按索引摘要拉取核验，再删除本次发布镜像、本题旧验证镜像和本题专用工具链探测镜像；未执行全局缓存清理。

`task.yaml` 的 `image` 与 `rebuilt_image` 均指向标准仓库的 `latest`。验收后的 Dockerfile、eval.sh、test.patch、tests.json、task.yaml 和本题验收说明已推送 DS，提交为 [3052ceb](https://github.com/Alex-cpu0814/clb-72-deepseek-v4-flash-0731/commit/3052cebeb83d49968c995e6170dc080482c36d66)。本地完整输入校验值、报告、远端清单和清理记录保存在 `scratch/lwjgl3-418-slim-20261203/`。

## 历史全量验收

在 WSL 2 和 Linux amd64 Docker 环境中，使用仓库固定的 SWE-bench 5.0.2 对全部 72 条任务运行评测。

| 对照 | 已完成 | 判定为已修复 |
| --- | ---: | ---: |
| 参考补丁（Gold） | 72 | 72 |
| 无关补丁 | 72 | 0 |

无关补丁均成功应用并执行测试。junixsocket 160 的参考补丁在首轮并行评测中触发 Maven 超时，串行复测通过。

[历史验证、迁移和复现记录](https://github.com/Alex-cpu0814/swe-bench-clb-tasks/blob/3b916e2fbc756ce8868b93b2a46d93c32f0ddeef/docs/validation.md)

## Fast Histogram 159 源码重建（2026-11-18）

从固定摘要的公开 Python 3.6.15 基础镜像开始，禁用构建步骤缓存，安装固定版本依赖并从 GitHub 检出 Base 提交。不使用现成的 CLB 任务镜像，也不依赖本地源码或依赖归档。

- 新旧环境的 Base 提交、Python 版本、GCC 版本及 Python 包版本清单一致。这些检查不代表镜像逐字节相同。
- 新镜像未包含修复提交对象、新增隐藏测试及评测辅助脚本。
- 官方评测：参考补丁 1/1 已修复；仅新增标记文件的无修复补丁 0/1 已修复，两次均无环境错误。
- 直接运行评测脚本且不应用候选补丁：目标测试失败，三个回归测试通过。空补丁通过此方式验证，以避免评测器直接跳过空预测。
- 验证后删除本次测试镜像及独立构建缓存，保留构建与评测日志。现有 Docker Hub 镜像未更新。

这一构建与评测结论仅覆盖 159。

## 全量 Dockerfile 迁移（2026-11-18）

72 条源码构建配方已补齐，并由 `dockerfile_gen/fixtures/environments/` 生成到对应任务目录。构建参数具备默认值；7 条原先需要本机归档的任务改为在 Dockerfile 中检出源码并下载依赖；旧版本地工具链镜像改为公开基础镜像构建阶段。评测文件、参考补丁、测试补丁及任务元数据保持不变。

本轮只执行生成一致性、构建文件与脚本的静态检查，没有进行新的镜像构建，也未替换 Docker Hub 镜像。159 以外的 71 条仍需逐题验证实际构建、环境一致性和修复前后测试结果。前面的 72/72 评测结果属于原有发布镜像，不能作为这些新配方已全部验证的依据。

## Fast Histogram PR #52 和 #21（2026-11-19）

分别重建 case159 和 case160。Docker Hub 前端认证超时，本轮在临时配方中去掉 `# syntax=...` 行，由 Docker 内置前端执行相同的构建步骤。两条任务的新旧镜像 Base、Python、GCC 和 Python 包版本一致。

| 原案例 | 新任务 ID | Gold | 未修复对照 |
| --- | --- | --- | --- |
| case159 | `astrofrog__fast-histogram-52` | 目标 1/1、回归 3/3 通过 | 目标 0/1、回归 3/3 通过 |
| case160 | `astrofrog__fast-histogram-21` | 目标 1/1、回归 2/2 通过 | 目标 0/1、回归 2/2 通过 |

这两条任务率先采用上游 PR 编号。`task.yaml` 的 `previous_instance_id` 记录改名前的任务 ID，`image` 记录用于复跑 v1 的 Docker Hub 地址。旧预测若用于新任务目录，应先按[实例映射表](instance-id-map.tsv)更新 `instance_id`。

## 上游编号和 v2 镜像

72 条任务均已获得上游编号，其中 40 条使用已核实的修复 PR，32 条依据原始 Issue。junixsocket 的两个修复提交同属 Issue #90，分别使用 `kohlschutter__junixsocket-case160-90` 和 `kohlschutter__junixsocket-case161-90`。`rebuilt_image` 记录对应的 v2 镜像名。

JEP Issue #79 的配方固定到 CentOS 7.9.2009 的 amd64 镜像，Yum 依赖来自 CentOS Vault，Anaconda 来自官方归档。新镜像在 Gold 评测中通过 1 项目标测试和 130 项回归测试，已按 `:latest` 推送并核对摘要。[Docker Hub 镜像](https://hub.docker.com/r/yutu0814/sweb.eval.x86_64.ninia_1776_jep-79/tags)

## Fast Histogram PR #21 镜像配方更新（2026-11-25）

`astrofrog__fast-histogram-21` 从固定的公开基础镜像禁用缓存重建，平台为 `linux/amd64`。本地标签为 `clb-local/fast-histogram-21:workflow-20261125`，镜像 ID 为 `sha256:c3d6af9658dcc53be35a198ca46e7deefaa1bb58013e7b9324dc4e9522ca0246`。C 扩展编译和导入成功，最终 `HEAD` 为 `76b6f57a27f31cdefc23444f91611a00c9b4332d`，跟踪文件相对该提交无差异。

| 对照 | SWE-bench run ID | 目标测试 | 回归测试 | 判定 |
| --- | --- | --- | --- | --- |
| Gold | `image-build-fast-histogram-21-20261125-gold` | 1/1 通过 | 2/2 通过 | 已修复 |
| 未修复 | `image-build-fast-histogram-21-20261125-unfixed` | 0/1 通过 | 2/2 通过 | 未修复 |

两组报告位于各自的 `logs/evaluation/<run-id>/`，均无评测错误。生成后的 Dockerfile 已上传到实验仓库。[发布提交](https://github.com/Alex-cpu0814/clb-72-deepseek-v4-flash-0731/commit/05f26181c297d1f629a1511554059c44c868323a)

## 公共 Dockerfile 模板试点（2026-11-25）

Fast Histogram #21 和 LWJGL #409 接入[公共模板](../dockerfile_gen/fixtures/Dockerfile.template)。全量生成一致性检查覆盖 72 题。

| 任务 | 本地镜像 | Gold（目标 / 回归） | 未修复对照（目标 / 回归） |
| --- | --- | --- | --- |
| Fast Histogram #21 | `clb-local/fast-histogram-21:shared-template-20261125` | 1/1、2/2 通过 | 0/1、2/2 通过 |
| LWJGL #409 | `clb-local/lwjgl3-409:shared-template-bundle-20261125` | 1/1、1/1 通过 | 0/1、1/1 通过 |

Fast Histogram 按生成的配方构建，评测记录的运行 ID 为 `shared-template-20261125-astrofrog__fast-histogram-21-{gold,unfixed}`。LWJGL 的公开依赖下载遇到 TLS 错误。本地对照从同一基准提交检出，使用已有镜像的依赖缓存，按评测脚本的绑定选项编译核心原生库。该镜像通过 `HEAD` 与工作区检查，对照运行 ID 为 `shared-template-bundle-20261125-lwjgl__lwjgl3-409-{gold,unfixed}`。LWJGL 正式配方的公开来源构建尚待验证。

## Fast Histogram #21 公共模板配方发布（2026-11-26）

用当前模板生成的 Dockerfile 禁用构建步骤缓存，在 `linux/amd64` 上重建 `clb-local/fast-histogram-21:template-20261126`。镜像 ID 为 `sha256:68a3d11d8c9ab7b138d103a23a07694ce99859d56012195e21fe216dae68c9bb`。首次访问 Debian 归档源遇到 TLS 错误，使用本机代理重跑同一份 Dockerfile 成功。

新镜像的 `HEAD` 为 `76b6f57a27f31cdefc23444f91611a00c9b4332d`，工作区干净，没有晚于基准提交的可见提交。旧镜像 `workflow-20261125` 和新镜像的 Python 3.6.15、GCC 8.3.0、Python 包版本清单及原生扩展导入结果一致。新镜像通过 APT 安装 Git 2.20.1，构建日志确认已完成 Git 清理。

| 对照 | SWE-bench run ID | 目标测试 | 回归测试 | 判定 |
| --- | --- | --- | --- | --- |
| Gold | `fast-histogram-21-template-20261126-gold` | 1/1 通过 | 2/2 通过 | 已修复 |
| 未修复 | `fast-histogram-21-template-20261126-unfixed` | 0/1 通过 | 2/2 通过 | 未修复 |

两组对照均成功应用补丁并执行测试，评测报告在 `logs/evaluation/<run-id>/`。实验仓库只更新本题 Dockerfile，远端文件内容已与无缓存构建的输入核对一致。[发布提交](https://github.com/Alex-cpu0814/clb-72-deepseek-v4-flash-0731/commit/58795d427343a22f3b6778c0ddf9e0350a2d34f0)

## Fast Histogram #21 候选镜像（2026-11-26）

- 任务为 `astrofrog__fast-histogram-21`，基准提交为 `76b6f57a27f31cdefc23444f91611a00c9b4332d`。
- Docker Hub 候选标签为 `yutu0814/sweb.eval.x86_64.astrofrog_1776_fast-histogram-21:template-20261126`。镜像索引摘要为 `sha256:4ae1d9b08de8d7bb7df40f0a3ef4f81191c684af25363e07b2b0efa991b1d610`，`linux/amd64` 清单摘要为 `sha256:27560a4bb97c456fad64d0238859ccf78f6a3c6349da4e7df2538c734e76b082`。[Docker Hub 标签](https://hub.docker.com/r/yutu0814/sweb.eval.x86_64.astrofrog_1776_fast-histogram-21/tags?name=template-20261126)
- 已核对远端平台清单使用与本地验收镜像相同的配置摘要。上传前后 `latest` 均为 `sha256:a849d454973ec10bd4136dc81784a0d125e29a4ddd33cf01e466e1ccbab1aa8e`。
- 构建和评测使用的文件与 [DeepSeek 实验仓库提交 `df56db8`](https://github.com/Alex-cpu0814/clb-72-deepseek-v4-flash-0731/tree/df56db8c7ddfe853077aca0c0edd34bc1b5f165d/cases/astrofrog__fast-histogram-21) 一致。

| 对照 | SWE-bench run ID | 目标测试 | 回归测试 | 判定 |
| --- | --- | --- | --- | --- |
| Gold | `fast-histogram-21-candidate-20261126-gold` | 1/1 通过 | 2/2 通过 | 已修复 |
| 未修复 | `fast-histogram-21-candidate-20261126-unfixed` | 0/1 通过 | 2/2 通过 | 未修复 |

确认远端摘要后，删除本地 `compact-20261126` 标签和同一镜像的本地 Docker Hub 标签，并核对本机已无法按该镜像 ID 查到它。

## Fast Histogram #21 合并 Git 与项目构建步骤（2026-11-26）

公共模板把基准源码检出、Git 清理和项目预编译放进同一个 `RUN <<'EOF_b1406053c7c0'`，在构建结束时检查 `HEAD` 和工作区。两份试点的 Bash 语法检查和 72 题的生成一致性检查均通过。

Fast Histogram #21 的新配方在 `linux/amd64` 上构建成功。镜像为 `clb-local/fast-histogram-21:joined-run-20261126`，ID 为 `sha256:de8e34c8eaa98c514280ec66e1e0e420b6325ee0b9400b4922d8ea08dd52cb89`。基准提交、工作区和 C 扩展导入检查通过。

| 对照 | SWE-bench run ID | 目标测试 | 回归测试 | 判定 |
| --- | --- | --- | --- | --- |
| Gold | `fast-histogram-21-joined-run-20261126-gold` | 1/1 通过 | 2/2 通过 | 已修复 |
| 未修复 | `fast-histogram-21-joined-run-20261126-unfixed` | 0/1 通过 | 2/2 通过 | 未修复 |

## Fast Histogram #52 公共模板与评估脚本联合验收（2026-11-26）

Dockerfile 用单个 Bash `RUN` 检出 `085efdad6570e25440beab781ef70e1f81605c12`、清理 Git 历史、编译 C 扩展和检查工作区。保留上游 `v0.8` 标签，确认项目版本为 `0.8`，NumPy 为 `1.15.4`，pytest 为 `5.4.2`。评估脚本直接执行 `pytest`，候选补丁应用后仍强制重编译 C 扩展。72 题生成一致性检查通过。

验证使用本地 `linux/amd64` 镜像 `clb-local/fast-histogram-52:template-review-20261126`，ID 为 `sha256:51912a897f3e25c5cdcd168e15aded834748dbd9370a88dd480593db9173259d`。

| 对照 | SWE-bench run ID | 目标测试 | 回归测试 | 判定 |
| --- | --- | --- | --- | --- |
| Gold | `fast-histogram-52-template-20261126-gold` | 1/1 通过 | 3/3 通过 | 已修复 |
| 未修复 | `fast-histogram-52-template-20261126-unfixed` | 0/1 通过 | 3/3 通过 | 未修复 |

## junixsocket #97 公共模板配方发布（2026-11-27）

新配方在 `linux/amd64` 上构建为 `clb-local/junixsocket-97:template-source-20261127`，复用了已安装系统依赖的构建层。Git 2.25.1 在移除 `origin` 前清理 `origin/HEAD`。容器启动后核对 `HEAD` 为 `4f7667c4655712fc7371c0dbab0de5bf785e5d3d`，工作区干净，修复提交对象、临时依赖预热源码和项目自有 Maven 产物均已清除。

| 对照 | SWE-bench run ID | 目标测试 | 回归测试 | 判定 |
| --- | --- | --- | --- | --- |
| Gold | `junixsocket-97-template-source-20261127-gold` | 1/1 通过 | 1/1 通过 | 已修复 |
| 未修复 | `junixsocket-97-template-source-20261127-base` | 0/1 通过 | 1/1 通过 | 未修复 |

两个对照均成功应用补丁并实际执行测试。Docker Hub 候选标签为 `template-20261126`，索引摘要为 `sha256:3e265a0241829de11903dd5a16f8be2a77ebd789050bf5e41f30280642a2007f`，`linux/amd64` 清单摘要为 `sha256:92943bb3c74beb7a6aaf57cf9e4f0b6c3aee797912daf344e09aef91871d58ee`。DS 提交只添加本次验收的 Dockerfile，远端 `eval.sh` 与验收使用的脚本逐字节一致。确认远端摘要后已删除本地候选镜像。[Docker Hub 标签](https://hub.docker.com/r/yutu0814/sweb.eval.x86_64.kohlschutter_1776_junixsocket-97/tags?name=template-20261126) · [DS 提交](https://github.com/Alex-cpu0814/clb-72-deepseek-v4-flash-0731/commit/9e31176e35342c91d746521b930de0e38e1daff8)

## junixsocket #90（case160）公共模板配方发布（2026-11-27）

验收使用 `linux/amd64` 镜像 `clb-local/junixsocket-case160-90:template-source-20261127`。容器启动后核对 `HEAD` 为 `ba3d20f60e7fbf1a49ae1f4bac09111299d104ee`，工作区干净，Maven 项目产物已清理。原评估入口继续用 Maven Surefire 运行读、写两个超时用例。未修复对照的写超时用例已进入 Surefire，达到脚本时限后记为失败。

| 对照 | SWE-bench run ID | 目标测试 | 回归测试 | 判定 |
| --- | --- | --- | --- | --- |
| Gold | `junixsocket-case160-90-template-source-20261127-gold` | 1/1 通过 | 1/1 通过 | 已修复 |
| 未修复 | `junixsocket-case160-90-template-source-20261127-base` | 0/1 通过 | 1/1 通过 | 未修复 |

Docker Hub 候选标签为 `template-20261126`，索引摘要为 `sha256:4e2e29cb29f09d0608e426ce7de4376633be358f79aa3d8ea4c8aff8b442c9b7`，`linux/amd64` 清单摘要为 `sha256:27cad55c45ea2b0776c0159574b53c5c8b523388cb46bf278a8512acb983de8f`。DS 提交添加了验收的 Dockerfile。远端 `eval.sh` 与验收版本逐字节一致。确认远端摘要后已删除本地候选镜像。[Docker Hub 标签](https://hub.docker.com/r/yutu0814/sweb.eval.x86_64.kohlschutter_1776_junixsocket-case160-90/tags?name=template-20261126) · [DS 提交](https://github.com/Alex-cpu0814/clb-72-deepseek-v4-flash-0731/commit/71f21f81981ac344095a805a387779bc79ee950e)

## junixsocket #90（case161）公共模板配方发布（2026-11-27）

验收使用 `linux/amd64` 镜像 `clb-local/junixsocket-case161-90:template-source-20261127`。容器启动后核对 `HEAD` 为 `1df1513c64079a5100cdc2a372558e1f77849c0f`，工作区干净，Maven 项目产物已清理。两个对照均成功应用补丁并实际执行两个 Surefire 用例。未修复版本的目标用例由 Surefire 报告为断言失败。

| 对照 | SWE-bench run ID | 目标测试 | 回归测试 | 判定 |
| --- | --- | --- | --- | --- |
| Gold | `junixsocket-case161-90-template-source-20261127-gold` | 1/1 通过 | 1/1 通过 | 已修复 |
| 未修复 | `junixsocket-case161-90-template-source-20261127-base` | 0/1 通过 | 1/1 通过 | 未修复 |

Docker Hub 候选标签为 `template-20261126`，索引摘要为 `sha256:8682b90df8a0de93fb2620cf85ae10f18799c4a4e1af5a73bb5dde8c022a782f`，`linux/amd64` 清单摘要为 `sha256:03c71427fe295b5e6fe5ef11211b97b392fefb9af8afd7589ddcf7308eef25d6`。DS 提交添加了验收的 Dockerfile。远端 `eval.sh` 与验收版本逐字节一致。确认远端摘要后已删除本地候选镜像。[Docker Hub 标签](https://hub.docker.com/r/yutu0814/sweb.eval.x86_64.kohlschutter_1776_junixsocket-case161-90/tags?name=template-20261126) · [DS 提交](https://github.com/Alex-cpu0814/clb-72-deepseek-v4-flash-0731/commit/d92d4c32e2d14916631e20d1b4b45c4c6445fd50)

## junixsocket #140 公共模板配方发布（2026-11-27）

验收使用 `linux/amd64` 镜像 `clb-local/junixsocket-140:template-source-20261127`。Ubuntu 软件源改用 HTTPS，并启用下载重试。八个 JAR 均通过原配方中的 SHA-256 校验。容器启动后确认 `HEAD` 为 `71a134bce58a22fb17a7a14f00799196c0c71a60`，工作区干净，Java 为 Temurin 8u504，Python 为 3.10.12。

| 对照 | SWE-bench run ID | 目标测试 | 回归测试 | 判定 |
| --- | --- | --- | --- | --- |
| Gold | `junixsocket-140-template-source-20261127-gold` | 2/2 通过 | 41/41 通过 | 已修复 |
| 未修复 | `junixsocket-140-template-source-20261127-base` | 0/2 通过 | 41/41 通过 | 未修复 |

Docker Hub 候选标签为 `template-20261126`，索引摘要为 `sha256:6cc153630416fdfd5057fd60dbe29c9dc69ccf13405865a99336c74224e849e9`，`linux/amd64` 清单摘要为 `sha256:6aa0fc028c48b8de33e2118c229b354ef89d4a8f063fd180f850641b3dba4b06`。DS 已同步验收使用的 Dockerfile 和原评估脚本。确认远端摘要后已删除本地候选镜像。[Docker Hub 标签](https://hub.docker.com/r/yutu0814/sweb.eval.x86_64.kohlschutter_1776_junixsocket-140/tags?name=template-20261126) · [DS 提交](https://github.com/Alex-cpu0814/clb-72-deepseek-v4-flash-0731/commit/cc10e08d56d375d3a9c61380a3e20ec7ba07e715)

## junixsocket #140 Maven 本地验收（2026-11-29）

本地镜像 `clb-local/junixsocket-140:maven-20261129` 为 `linux/amd64`，镜像 ID 为 `sha256:8924a3cbd583f71751573d412282a6ed19a8c1b8a5dce73659b469604355d6e9`。启动后核对 Base `71a134bce58a22fb17a7a14f00799196c0c71a60`、干净工作区以及 Maven 本地仓库中无项目预编译产物。构建使用 Maven 3.9.9、Temurin 17.0.15 和 Clang 10.0.0。默认 Ubuntu 软件源连接失败后，配方改用仍校验 Ubuntu 签名的 HTTPS 镜像。

| 对照 | SWE-bench run ID | 目标测试 | 回归测试 | 判定 |
| --- | --- | --- | --- | --- |
| Gold | `junixsocket-140-maven-20261129-gold` | 1/1 通过 | 1/1 通过 | 已修复 |
| 未修复 | `junixsocket-140-maven-20261129-base` | 0/1 通过 | 1/1 通过 | 未修复 |

两组 Surefire 日志均记录了两个实际执行的方法，跳过数为 0。未修复对照因加载无效 ELF 抛出预期的 `UnsatisfiedLinkError`。本次验收使用本地镜像。

## junixsocket #135 公共模板配方发布（2026-11-27）

验收使用 `linux/amd64` 镜像 `clb-local/junixsocket-135:template-source-20261127`。容器启动后确认 `HEAD` 为 `2a159927761424440f7dbd7674992e4b5273a459`，工作区干净，Maven 项目产物已清理。Maven 3.9.9 和 Temurin 17.0.15 执行了两组 Surefire 对照。未修复版本的 `testLargeBody` 由 Surefire 报告失败，`testHTTPOverUnixDomain` 通过。

| 对照 | SWE-bench run ID | 目标测试 | 回归测试 | 判定 |
| --- | --- | --- | --- | --- |
| Gold | `junixsocket-135-template-source-20261127-gold` | 1/1 通过 | 1/1 通过 | 已修复 |
| 未修复 | `junixsocket-135-template-source-20261127-base` | 0/1 通过 | 1/1 通过 | 未修复 |

Docker Hub 候选标签为 `template-20261126`，索引摘要为 `sha256:2ef23ae91025a0af070dac0244664032b620d1ef6e298b8b5ae0fde5f032fe07`，`linux/amd64` 清单摘要为 `sha256:29faeacab8d337e8dce51345fd1ebacf8de3750c33bf18c204b50cb0859c6a04`。DS 已同步验收使用的 Dockerfile 和原评估脚本。确认远端摘要后已删除本地候选镜像。[Docker Hub 标签](https://hub.docker.com/r/yutu0814/sweb.eval.x86_64.kohlschutter_1776_junixsocket-135/tags?name=template-20261126) · [DS 提交](https://github.com/Alex-cpu0814/clb-72-deepseek-v4-flash-0731/commit/dd9562e6825babac11dc30b9b00b0a72b35b308f)

## junixsocket #81 公共模板配方发布（2026-11-27）

验收使用 `linux/amd64` 镜像 `clb-local/junixsocket-81:template-source-20261127`。多阶段配方保留 Ubuntu 16.04 的 glibc 2.23，并通过 QEMU 加载 CentOS 的 glibc 2.12。JDK 为 AdoptOpenJDK 8u292，Python 为 3.5.2，Clang 为 3.8.0。软件包下载主要通过 Ubuntu 官方归档源的 HTTPS 接口完成。Git 2.7.4 在移除 `origin` 前清理 `origin/HEAD`。容器启动后确认 `HEAD` 为 `90716d6008c5c9cfa8a061f3d23531acaea29777`，工作区干净。

| 对照 | SWE-bench run ID | 目标测试 | 回归测试 | 判定 |
| --- | --- | --- | --- | --- |
| Gold | `junixsocket-81-template-source-20261127-gold` | 1/1 通过 | 35/35 通过 | 已修复 |
| 未修复 | `junixsocket-81-template-source-20261127-base` | 0/1 通过 | 35/35 通过 | 未修复 |

两个对照均实际执行 36 项 JUnit 测试。Docker Hub 候选标签为 `template-20261126`，索引摘要为 `sha256:88aa875765a80cec542bc328850d20fe502e9bdab0470cff7facf946b21eca99`，`linux/amd64` 清单摘要为 `sha256:e7fa5a18db2c5dfcbea440ff76687da60df0dbdd3119b143d22a2fbfd298cc5d`。DS 已同步验收使用的 Dockerfile 和原评估脚本。Docker Hub 官方 API 确认远端两个摘要均与本地一致，随后删除了本地候选镜像。[Docker Hub 标签](https://hub.docker.com/r/yutu0814/sweb.eval.x86_64.kohlschutter_1776_junixsocket-81/tags?name=template-20261126) · [DS 提交](https://github.com/Alex-cpu0814/clb-72-deepseek-v4-flash-0731/commit/e1e9867962cfbd5a8039eebf3a97e3dbcb59413c)
