# OpenEDA Nexus

面向 Codex 等支持 Agent Skills 的工具，探索嘉立创 EDA、机械 CAD 与二维工程图之间的协同工作流。

技能标识暂定为 `openeda-nexus`。Nexus 表示连接枢纽，体现电子设计、机械结构与工程图之间的协作。

**当前状态：已实现开源广场项目搜索。** 跨软件协同工作流尚未实现，项目整体范围和参赛赛道尚未最终确定。

## 搜索开源广场

需要 Python 3.8 或以上及网络连接，不需要安装第三方 Python 包。运行以下命令可获得 JSON 项目列表：

```powershell
python skills/openeda-nexus/scripts/search_oshwhub.py TP4056 --page-size 2
python skills/openeda-nexus/scripts/search_oshwhub.py 温湿度 --page 2 --page-size 2
python skills/openeda-nexus/scripts/search_oshwhub.py openeda-nexus-no-such-project-zq987654 --page-size 2
```

前两例预期分别返回包含匹配项目的第一页、第二页；第三例预期返回空列表。实际结果随平台数据变化。`--sort` 支持 `relevance`、`views`、`like`、`collect` 和 `new`；可用 `--help` 查看用法。失败时错误输出到 stderr，退出码非零。

该功能调用搜索网页使用的站内接口，匿名访问已实测；接口未发现公开稳定性承诺，可能变化。结果包含名称、链接、简介、作者和页面信息，但不能证明电路正确、许可证或工程文件是否可用；后两项为 `null`，需要查看项目详情核实。Skill 使用说明见 [SKILL.md](skills/openeda-nexus/SKILL.md)。将 `skills/openeda-nexus/` 整个目录放入所用 Agent 的技能目录即可使用。

## 初步方向

以嘉立创 EDA CLI 或 `.eprj3` 工程为起点，研究如何提取和传递板框、安装孔、接口位置等数据，辅助机械建模、二维出图和工程变更后的复核。具体能力以实现和实际测试结果为准。

初步设想的首个场景是 PCB、外壳和安装图之间的数据交接；输入格式、可支持的软件版本和验收边界仍需验证。

## 相关上游项目

本项目计划通过公开接口和各自的安装方式与下列项目协作。本仓库不包含这些上游项目的源码或安装包，相关项目及其授权条件以各自仓库为准。截至 2026-12-04，`easyeda-api-skill` 仓库未发现明确的许可证文件，后续若需要复制或分发其内容，应先核实授权。

- [嘉立创 EDA CLI Skill](https://github.com/easyeda/easyeda-cli-skill)
- [嘉立创 EDA API Skill](https://github.com/easyeda/easyeda-api-skill)
- [嘉立创 EDA 扩展 API Agent](https://github.com/easyeda/eext-easyeda-api-agent)
- [OmniSolidWorks-Skill](https://github.com/Haruhi764/OmniSolidWorks-Skill)
- [OmniCAD-Skill](https://github.com/Haruhi764/OmniCAD-Skill)

## 开发与验收状态

| 目标 | 当前状态 |
| --- | --- |
| 确定项目范围、输入输出和可量化验收标准 | 待完成 |
| 搜索开源广场公开工程 | 已实现；中英文关键词、分页与空结果已实测 |
| 接入嘉立创 EDA CLI 或 `.eprj3` 工程 | 待实现、待验证 |
| 实现跨软件数据交接与变更复核 | 待实现、待验证 |
| 准备至少三个可运行案例及复现说明 | 搜索命令示例已提供；完整设计工作流案例待完成 |
| 记录模型、软件版本和真实运行证据 | 待完成 |

其他功能的安装步骤、案例及验收证据将在实现并验证后补充。

## 赛事信息

项目拟参与 [嘉立创 EDA AI 驱动硬件开发工具生态热身赛](https://oshwhub.com/activities/ai-hardware-tool-ecosystem)，实际立项及报名状态以官方平台为准。

赛事主页和灵感库目前使用了两种不同的话题表述，先一并保留，提交前核对最新官方要求：

`#嘉立创EDA AI生态热身赛`

`#嘉立创EDA CLI API AI硬件开发工具生态热身赛`
