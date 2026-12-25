# Robotic 保全复刻

[English README](README.md) | 简体中文 | [保全与许可范围](FIRST_PARTY_SCOPE.md)

本仓为原生 GitHub 公开 fork，用于保留上游历史、源文件和导出数据；并非原作者官方版本。直接上游为 [geri4/robotic](https://github.com/geri4/robotic)，最初项目为 [LEXUGE/robotic](https://github.com/LEXUGE/robotic)。冻结主线 [de5a80db](https://github.com/SheungYuPau/robotic/commit/de5a80dbbee068fcfc524dd39e0ab44c615cfe44)，另保留 [Gcore 导出分支 c7df0fb3](https://github.com/SheungYuPau/robotic/commit/c7df0fb30cbd67f90f6213736673219fb21ee4f5)，不自动合并。数据截至 2026-12-20 12:01:20 UTC，非实时名单。

## 查看与核验

1. 查阅 [来源及日期记录](data/anthropic.json)、[明文前缀](data/ips.txt)、[nftables 文件](anthropic.nft) 和 [Cloudflare 导出](cloudflare/)。
2. Python 3.10+ 下运行 `python3 preservation/check.py` 和 `python3 data/update.py --check`。前者核对冻结原件、许可及提交元数据，后者只读检查导出与本地数据是否一致；不刷新来源、不应用规则。
3. 默认分支 CI 在推送、PR、手动触发时只读验证；原有定时回写工作流保留在历史中，但主线已替换为只读版本。不要在辅助分支手动运行原工作流。
4. 如果拥有必要权利且确实需要刷新，只在隔离副本中运行上游刷新工具，审核来源、日期、地址变化和差异后决定是否采用新版，不自动覆盖保全原件。

## 边界

IP/ASN 规则只能选择已识别网络来源，不验证访问者真实身份。共享、变化或重新分配的地址可能误伤；其他路径可能绕开。nftables 主机输入规则也可能拦截回复流量，不等于转发链控制。Cloudflare 规则仅适用于所选代理域名或区域。只在有权管理的环境部署，先验证并保留独立管理和回滚路径。本仓不自动修改任何服务器、防火墙或 Cloudflare 配置。

## 许可

冻结分支均未发现上游根 LICENSE。公开 fork 不代表可替原作者重许可。只有 [FIRST_PARTY_SCOPE.md](FIRST_PARTY_SCOPE.md) 指定的本方新增原创部分按 [MITNC-1.0 + SheungYuPau R1](preservation/LICENSE) 授权，原作者代码、数据、原 README 与第三方材料保持其原有权利状态，本仓不对其授予新权利。该许可条件并非技术访问阻断，进一步再分发应核查相应权利。
