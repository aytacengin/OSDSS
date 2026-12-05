# 测试

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/testing.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/testing.tr.md) · **简体中文** · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/testing.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/testing.ar.md)

</div>

每项工作开始及发布前运行 `python tools/check_languages.py`，检查五语言覆盖、导航及审阅记录；语义等价仍需审查。GitHub Actions 先检查语言，再运行包测试。

完整套件安装 `python -m pip install ".[boards,board-ui]"`。Push/PR 在 Windows/Linux 的 Python 3.11/3.13 测试已安装包，可发现遗漏的数据。覆盖配置、准确型号选择、独立能力、不可变目录、CLI、翻译、本地文件、PDF/SVG、准确 net 关系和 offscreen Qt 点击。不会控制用户桌面，也不测试校准、刷写、参数写入或电池通信。

设备适配器尚未发布，因此无硬件测试程序。未来 PR 需提供机型专用计划，贡献者在自己设备上执行，GitHub 主机没有连接其无人机。报告需包含 commit/系统/依赖、型号/硬件修订/固件、必要的电池/控制器、模块/操作、前提/预期、实际结果/超时/不确定性、证据类型及限制。

捕获前重新发现 USB 拓扑，不复用旧地址/hub；模式转换可能改变地址、PID、端点和 COM。用设备佐证信息与物理拓扑核对身份，COM 名或通用序列号不足。重连后确认捕获仍含目标流量；运行中的捕获程序或 PCAP 头部不是成功证据。

不要为验证记录器反复做固件/补丁操作，优先已有记录、离线测试和适当只读诊断。确认响应不等于完成。原始捕获须审查隐私与分发权后再公开；合成样本要标明且不能证明硬件兼容。

## 命令与 API 示例

```bash
python -m unittest discover -s tests -v
python -m drone_service check-profiles
```
