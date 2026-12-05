# Questions and support

<div dir="ltr">

**English** · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/SUPPORT.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/SUPPORT.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/SUPPORT.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/SUPPORT.ar.md)

</div>

Use [New issue](https://github.com/aytacengin/OSDSS/issues/new/choose) and choose the matching form:

- **Bug report:** something in the current library behaves incorrectly.
- **Feature proposal:** suggest a model, module or operation.
- **Test report:** report the result and scope of an actual test.
- **Question:** ask about installation, the architecture or contributing.

Check existing issues first and add useful information to the original thread when appropriate. State the code revision or version and your operating system. Include model and firmware only when relevant.

Reports can be written in English, Turkish, Simplified Chinese, Hindi or Arabic. Maintainers may ask for more information. A submitted request is not a guarantee that a feature will be implemented.

Catalog/document tools and experimental normal device services are available, including serial/LibUSB connections, model reading, indexed parameters and narrowly scoped gimbal centering. No model/firmware combination is hardware-verified in OSDSS; full 10016 repair and the general UI/EXE are not implemented. Check the selected profile and the [normal-service guide](docs/normal-services.md) before reporting a result. Sensitive security reports belong in the private route described in [SECURITY.md](SECURITY.md).

Experimental advanced calibration now uses the Android-derived engine and the existing controller relay at `127.0.0.1:40007`. CLI trial profiles are WM231, WM232, WM162 and WA140; these are not hardware support claims. Physical-position prompts are delivered as events. Cancellation stops monitoring without confirming device stop; device-side `cancel` remains planned. No OSDSS model/firmware combination is hardware-verified. [Advanced calibration guide](docs/advanced-gimbal.md).
