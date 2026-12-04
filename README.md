# OpenEDA Nexus

面向 Codex 等支持 Agent Skills 的工具，探索嘉立创 EDA、机械 CAD 与二维工程图之间的协同工作流。

技能标识暂定为 `openeda-nexus`。Nexus 表示连接枢纽，体现电子设计、机械结构与工程图之间的协作。

**当前状态：项目刚启动，仍处于方案与环境准备阶段，尚无可运行的 Skill 或已验证的跨软件工作流。** 功能范围和参赛赛道尚未最终确定。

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
| 接入嘉立创 EDA CLI 或 `.eprj3` 工程 | 待实现、待验证 |
| 实现跨软件数据交接与变更复核 | 待实现、待验证 |
| 准备至少三个可运行案例及复现说明 | 待完成 |
| 记录模型、软件版本和真实运行证据 | 待完成 |

安装步骤、运行命令、案例预期结果、已知限制和具体验收证据将在功能实现并验证后补充。

## 赛事信息

项目拟参与 [嘉立创 EDA AI 驱动硬件开发工具生态热身赛](https://oshwhub.com/activities/ai-hardware-tool-ecosystem)，实际立项及报名状态以官方平台为准。

赛事主页和灵感库目前使用了两种不同的话题表述，先一并保留，提交前核对最新官方要求：

`#嘉立创EDA AI生态热身赛`

`#嘉立创EDA CLI API AI硬件开发工具生态热身赛`
