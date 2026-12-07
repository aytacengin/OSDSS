# Third-party notices

<div dir="ltr">

**English** · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/THIRD_PARTY_NOTICES.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/THIRD_PARTY_NOTICES.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/THIRD_PARTY_NOTICES.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/THIRD_PARTY_NOTICES.ar.md)

</div>

## OpenBoardView format reference

The XZZPCB reader in `src/drone_service/board_reader.py` was developed with the
OpenBoardView format reader as a reference. The Python implementation adds bounded
record parsing and explicit metadata limitations; it does not include FlexBV code.

Reference revision: `cc76e697c85efd2285134dfe2df0b7809e4a49d0`.

- [XZZPCBFile.cpp](https://github.com/OpenBoardView/OpenBoardView/blob/cc76e697c85efd2285134dfe2df0b7809e4a49d0/src/openboardview/FileFormats/XZZPCBFile.cpp)
- [MIT license](https://github.com/OpenBoardView/OpenBoardView/blob/cc76e697c85efd2285134dfe2df0b7809e4a49d0/LICENSE)

Copyright (c) 2016 Chloridite and OpenBoardView contributors

The MIT License (MIT)

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

## Additional format documentation

The public [XZZ format specification](https://github.com/AlexeyInwerp/BoardRipper/blob/293e3a973559d8fcd891bb00747be53289389bcb/docs/formats/XZZ_FORMAT.md)
was consulted for factual field layouts, text encoding and the published format
interoperability key. No BoardRipper implementation or documentation text is
included in this project. The same field offsets were checked against local files.

## Local document ownership

These notices cover software references, not the user's PDF/PCB documents.
The supplied board collection and its metadata are documented in the [board library](assets/board-library/README.md). No FlexBV executable or APK is distributed here.

## Optional USB library dependency

`libusb-package` is an optional `transport` dependency. Its Python code uses Apache 2.0; its native libusb library/source uses LGPLv2.1. See the [upstream license information](https://github.com/pyocd/libusb-package/blob/main/README.md#license).

## Google Android SDK Platform-Tools files

Selected Windows x86 files from the official 33.0.3 archive are retained unchanged. The upstream [NOTICE.txt](assets/tools/windows-x86/fastboot/NOTICE.txt) and [source.properties](assets/tools/windows-x86/fastboot/source.properties) accompany them; [manifest.json](assets/tools/windows-x86/fastboot/manifest.json) records the source archive and file hashes. These are separate third-party files, with their upstream notices preserved.

## Air reference helper files

The Air helper folder preserves reference `fastboot.exe` / `libusbex.exe`, a legacy `libusb0.dll`, and the official Google companion DLLs. Original notices and libusb license text are retained in the [folder](assets/tools/windows-x86/air-camera-service/README.md); [manifest.json](assets/tools/windows-x86/air-camera-service/manifest.json) records file-specific provenance and verification limits. The separate origin/license of the supplied `libusbex.exe` remains unestablished; these files are not relicensed under the project license. The retained `COPYING_LGPL.txt` comes from current upstream and contains LGPLv3; a match to the 1.2.6.0 release notice has not been established.

## Offline country and city data

Data by [Countries States Cities Database](https://github.com/dr5hn/countries-states-cities-database), release v5.2.0-export.1. The adapted country/city database remains under [ODbL 1.0](src/drone_service/location_data/LICENSE-ODbL-1.0.txt). Country display labels come from [Unicode CLDR 48.0.0](https://github.com/unicode-org/cldr-json/tree/48.0.0), Copyright © 2015-2024 Unicode, Inc., under [Unicode License v3](src/drone_service/location_data/LICENSE-Unicode-3.0.txt). Original source notices and README are retained in [location_data](src/drone_service/location_data); [provenance.json](src/drone_service/location_data/provenance.json) records sources, hashes, adaptations and coverage. The snapshot is community-maintained; city and region names retain source spelling, and not every settlement is included.

## Optional battery HID dependency

The optional `battery` extra uses [hidapi 0.15.0 / cython-hidapi](https://pypi.org/project/hidapi/0.15.0/). Its installed `LICENSE.txt` offers GPLv3, BSD-style or the original cython-hidapi license. The local Windows build collects `LICENSE.txt`, `LICENSE-gpl3.txt`, `LICENSE-bsd.txt` and `LICENSE-orig.txt` from the installed distribution; original notices are preserved. BatteryKiller EXEs and Silicon Labs reference DLLs are not the OSDSS battery runtime.

<!-- usb-bridge:start -->
## USB Nexus / cloudflared / Microsoft runtime

The USB Bridge adapter uses the local API of the unmodified **USB Nexus 1.1.3** command-line service, source commit `5607c00f30049df88dad6d1fbc92449eb50ff681`, under **GPL-3.0-or-later**. The build extracts its CLI and Windows USB support files from the hash-pinned upstream package; OSDSS controls their setup and use. The separate USB Nexus desktop and installer interface are not the OSDSS user interface. The distribution retains the complete corresponding upstream source and original notices.

The customer-side VirtualBox 7.2.20 USB drivers retain their upstream **GPL-3.0** notices; the technician-side **usbip-win2** installer retains its **BSD-2-Clause** license. Internet transport uses unmodified **cloudflared 2026.12.0** under **Apache-2.0** and the Python `websockets==17.4` dependency. The Windows setup payload also carries the unmodified **Microsoft Visual C++ x64 Redistributable 14.52.37029.0** under Microsoft's own license. These components are recorded in `third_party/usb-nexus/dependency-lock.json` and the generated support manifest. Preserve their vendor notices when redistributing the full package. No AirForge code or modified AirForge service is used.

[USB Nexus source](https://github.com/inversa-bilisim/usb-nexus/tree/5607c00f30049df88dad6d1fbc92449eb50ff681) · [usbip-win2](https://github.com/vadimgrn/usbip-win2) · [cloudflared](https://github.com/cloudflare/cloudflared/tree/2026.12.0) · [Microsoft runtime](https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist/)
The single-file `customer.exe` embeds `customer-compliance.zip` with `application-source.zip`, `LICENSES/` and the USB Nexus corresponding-source ZIP. The optional `--export-compliance` command exports that archive without overwriting an existing file. The release also provides corresponding source, compliance and build-manifest artifacts separately; they are not required to run the customer EXE. Preserve these notices and corresponding sources when redistributing.

The configured customer-facing website address redirects to the GitHub Release artifact; GitHub remains the host of the EXE and corresponding source downloads. This routing does not replace the license and source-distribution requirements.
<!-- usb-bridge:end -->
