# Robot Defensive Dev · 机器人防御性编程

[English](README.en.md) · [参与测试](CONTRIBUTING.md) · [报告实测结果](https://github.com/kong-ling-1234/robot-defensive-dev/issues/new/choose) · [Apache-2.0](LICENSE)

给 Codex 的机器人开发技能，附带两个可独立运行的 Python 工具。用同一份数据回答两个问题：**机器人走得准不准？控制程序有没有在指令过期后继续发送动作？**

项目包含 ROS 2、宇树 G1 / Go2、SDK2 和 Jetson 的排障建议。示例全部使用合成数据，无需机器人、ROS 或 SDK。两个脚本只读取文件或标准输入，不向硬件发送指令。

## 两分钟跑通示例

在装有 Git 和 Python 3 的终端执行。脚本仅使用标准库，Windows 可将 `python3` 换成 `py -3`。

```sh
git clone https://github.com/kong-ling-1234/robot-defensive-dev.git
cd robot-defensive-dev
python3 -m unittest discover -s tests -v
python3 scripts/motion_metrics.py --metric endpoint examples/before.csv examples/after.csv
```

先看测试输出末尾的 `OK`。再看 JSON 里的 `before.performance` 和 `after.performance`。示例假设两轮都从 0 米出发，以最后一个样本作为终点。

| 试验 | 目标距离 | 实测距离 | 终点误差 | 预期结果 |
| --- | ---: | ---: | ---: | --- |
| 修改前 | 2.00 m | 1.20 m | 40% | `outside_tolerance` |
| 修改后 | 2.00 m | 1.40 m | 30% | `normal` |

**再试一次**。把 `examples/after.csv` 最后一行的 `1.40` 改为 `1.39`，重新运行对比命令。误差将变为 30.5%，结果转为超差。恢复原值后再运行测试。

## 复现一次过期指令

在 Bash 中运行以下两条命令。PowerShell 用户可改用 `Get-Content examples/recovery.trace | py -3 scripts/check_trace.py --ttl-ms 100`，并替换样例文件名运行第二例。

```sh
python3 scripts/check_trace.py --ttl-ms 100 < examples/recovery.trace
python3 scripts/check_trace.py --ttl-ms 100 < examples/stale.trace
```

第一例通过，包含故障复位、重新授权与新指令。第二例**预期失败**，第 5 行出现 `forbidden send`。指令在 5 ms 到达，示例有效期为 100 ms，104 ms 可以发送，105 ms 已到期。这里的时间只用于离线演示。

| 工具 | 如何读结果 |
| --- | --- |
| [运动误差分析](scripts/motion_metrics.py) | 退出码 0 表示计算完成。查看 `performance.status` 判断性能。默认 tracking 汇总选定窗口内的误差，endpoint 只看末样本。零目标单独判断。 |
| [指令轨迹检查](scripts/check_trace.py) | 退出码 0 表示未发现模型内违规，1 表示违规，2 表示数据或参数无效。适用于单一控制源、最新指令覆盖旧值、故障后重新授权的模型。 |

## 在本地 Codex 中使用

先阅读 [技能指令](SKILL.md)。在任意目录执行以下命令，将技能安装到当前用户的 [Codex 技能目录](https://developers.openai.com/codex/skills/)。已有同名技能时请选择一份使用，避免重复加载。

```sh
git clone https://github.com/kong-ling-1234/robot-defensive-dev.git "$HOME/.agents/skills/robot-defensive-dev"
```

打开你的机器人项目，在 Codex 中输入以下请求。

> 使用 $robot-defensive-dev 检查导航节点退出后旧速度是否仍被转发。用假执行器和假时钟复现，记录第一条过期发送，最小修复后用相同输入复测。只做离线测试，不连接真机。

如只想评估运动误差，可导出 UTF-8 格式的 `t_ms,target,actual` 三列 CSV。按同一时基、单位、起点和运动阶段对齐数据。详见 [运动测试方法](references/motion-tests.md)、[故障测试表](references/fault-tests.md) 和 [平台核对表](references/platforms.md)。

## 使用边界

- **±30% 是本项目默认的运动性能容差**，边界包含在内。它不改变设备限速、保护距离、急停、停稳判据或现场放行条件。关键风险始终优先处理。
- 技能会指导 Codex 在授权范围内运行测试。首次使用请明确指定隔离仿真或离线回放。真机试验需要相应授权、现场监护、独立停止能力和有效反馈。
- 本仓库测试覆盖离线脚本。单个样本合格不能证明已停稳，离线检查不能证明实机安全。这里没有对特定机型作出认证或兼容性承诺。

欢迎提交失败样本、仿真记录和不同平台的复现结果。请先看 [贡献指南](CONTRIBUTING.md)，删除私人信息与设备标识。项目采用 [Apache License 2.0](LICENSE)。
