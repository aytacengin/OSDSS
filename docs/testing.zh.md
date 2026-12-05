# 测试

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/testing.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/testing.tr.md) · **简体中文** · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/testing.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/testing.ar.md)

</div>

每项工作开始及发布前运行 `python tools/check_languages.py`，检查五语言覆盖、导航及审阅记录；语义等价仍需审查。GitHub Actions 先检查语言，再运行包测试。

完整套件安装 `python -m pip install ".[boards,board-ui,transport]"`。Push/PR 在 Windows/Linux 的 Python 3.11/3.13 测试已安装包，可发现遗漏的数据。覆盖配置、准确型号选择、独立能力、不可变目录、CLI、翻译、本地文件、PDF/SVG、PCB net 关系和 offscreen Qt 点击。还用模拟连接测试正常串口/LibUSB 适配器、型号核对、相机读取、参数元数据/写入确认/回读以及云台回中状态。不操作真实无人机，也不控制用户桌面。通过测试不能证明硬件兼容；这些正常服务未实现固件刷写和电池通信。

[正常服务指南](normal-services.zh.md)说明已实现的实验性入口。参数 CLI 仅开放 WM231、WM232、WM162 和 WA140；云台回中仅限 WM162 参考测试范围。OSDSS 尚无型号/固件组合经过实机验证。完整 10016 修复、完整界面/EXE、刷写和电池流程尚未实现；高级校准有独立实验性 relay 入口。实机测试需要单独的型号/固件专用计划和适当设备，由贡献者在本地执行，不在 GitHub 测试主机执行。记录前提并核实实际结果，如实报告超时或不确定性。报告需包含 commit/系统/依赖、型号/硬件修订/固件、必要的电池/控制器、模块/操作、前提/预期、实际结果/超时/不确定性、证据类型及限制。

捕获前重新发现 USB 拓扑，不复用旧地址/hub；模式转换可能改变地址、PID、端点和 COM。用设备佐证信息与物理拓扑核对身份，COM 名或通用序列号不足。重连后确认捕获仍含目标流量；运行中的捕获程序或 PCAP 头部不是成功证据。

不要为验证记录器反复做固件/补丁操作，优先已有记录、离线测试和适当只读诊断。确认响应不等于完成。原始捕获须审查隐私与分发权后再公开；合成样本要标明且不能证明硬件兼容。

## 命令与 API 示例

```bash
python -m unittest discover -s tests -v
python -m drone_service check-profiles
```

实验性高级校准现使用从 Android 来源迁移的引擎及遥控器上已有的 `127.0.0.1:40007` relay。CLI 试用配置为 WM231、WM232、WM162、WA140，不代表实机支持声明。姿态提示通过事件传递。取消只停止监测，不确认设备停止；设备端 `cancel` 仍为计划状态。OSDSS 尚无机型/固件组合经过实机验证。[高级校准指南](advanced-gimbal.zh.md)。
