# 参与测试 · Contributing

请从无需硬件的测试开始。欢迎使用中文或英文提交反馈。  
Start with the offline suite. Reports in Chinese or English are welcome.

```sh
python3 -m unittest discover -s tests -v
```

- [提交测试结果或问题 / Report a test or bug](https://github.com/kong-ling-1234/robot-defensive-dev/issues/new/choose)
- [查看已有问题 / Browse issues](https://github.com/kong-ling-1234/robot-defensive-dev/issues)

## 复现问题 / Reproducing a result

1. 记录版本、环境、输入、命令、预期与实际结果。区分合成数据、回放、仿真和真机。  
   Include the revision, environment, input, command, expected and observed result. Identify synthetic data, replay, simulation or hardware.
2. 尽可能使用最小合成样本。列出首次偏差的行号或时刻。不要公开令牌、网络地址、序列号、现场地图、人脸或原始私有日志。  
   Prefer a minimal synthetic sample. Identify the first unexpected event. Remove credentials, addresses, serial numbers, site maps, faces and private logs.
3. 不要求真机复现。请勿为报告问题主动制造碰撞、失联或保护失效。涉及敏感漏洞时请勿在公开 Issue 发布利用细节。  
   Hardware reproduction is optional. Do not induce collisions, disconnects or protection failures on a physical robot. Keep sensitive vulnerability details out of public issues.

## 提交修改 / Pull requests

- 在自己的分支上只解决一个问题。修改脚本时补上可复现的回归测试。  
  Keep each change focused. Include a regression test for script changes.
- 运行上面的命令，附上修改前后的结果。请保持示例与自动化测试离线运行，避免引入第三方依赖。  
  Run the suite above and report before/after results. Keep fixtures and tests offline and standard-library only.
- 只提交有权按 [Apache-2.0](LICENSE) 贡献的内容。  
  Submit only material you have the right to contribute under [Apache-2.0](LICENSE).
