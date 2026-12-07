# DJI मॉडल और कैलिब्रेशन संदर्भ

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/model-matrix.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/model-matrix.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/model-matrix.zh.md) · **हिन्दी** · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/model-matrix.ar.md)

</div>

फ़र्मवेयर `01.00.1000` वाले DJI Spark (WM100A) पर OSDSS ने COM से विमान का सीरियल नंबर और फ़र्मवेयर संस्करण पढ़ा। गिम्बल ने 13 सेकंड में Joint Coarse और 27 सेकंड में Linear Hall पूरा होने की पुष्टि की। मानक गिम्बल कैलिब्रेशन कार्ड पर एक बार क्लिक करने से दोनों चरण क्रम से चलते हैं। प्रगति प्रतिशत में दिखती है। ड्रोन से पूरा होने की पुष्टि मिलने पर ‘पूर्ण’ दबाकर विंडो बंद करें।

ड्रोन के गिम्बल मेनू में पहला कार्ड मानक या उन्नत गिम्बल कैलिब्रेशन खोलता है। नीचे के त्रुटि कार्ड मॉडल के अनुसार बदलते हैं। Spark, Mavic Pro और Mavic Air को छोड़कर सभी सूचीबद्ध मॉडलों में 40021 दिखता है। मानक कैलिब्रेशन वाले मॉडलों में 40011 (Spark को छोड़कर) दिखता है। 10016 / 10017 का साझा कैमरा कार्ड इन 15 मॉडलों में दिखता है — Mavic Air 2, Air 2S, Mini 3 Pro, Mini 4 Pro, Mini 5 Pro, Mavic 4 Pro, Air 3, Air 3S, Flip, Neo, Neo 2, Avata 2, Avata 360, Lito 1, Lito X1.

गाइड में दिए गए 18 मॉडल पर उन्नत कैलिब्रेशन उपलब्ध है। `127.0.0.1:40007` पर स्थानीय कंट्रोलर रिले खोलें और दिशा संबंधी निर्देशों का पालन करें। Spark पर सामान्य कैलिब्रेशन उपलब्ध है। [उन्नत कैलिब्रेशन गाइड](advanced-gimbal.hi.md)।

स्रोत WM265E पर 2026-09-03 Joint Coarse सफलता बताता है, पर exact firmware/reviewed log यहाँ नहीं। WA151 का 2026-09-04 प्रयास yaw center न होने से विफल है। ये Android या सभी firmware के निष्कर्ष नहीं।

| ड्रोन / प्रोफ़ाइल | कोड | Android advanced | Desktop advanced | Factory mode | Firmware update |
| --- | --- | --- | --- | --- | --- |
| [DJI Agras MG-1](../src/drone_service/profiles/agras-mg-1.json) | `MG1` | सूची में नहीं | सक्रिय: DevMode | स्रोत में सक्रिय | Mapping नहीं |
| [DJI Agras MG-1S](../src/drone_service/profiles/agras-mg-1s.json) | `MG1S` | सूची में नहीं | सक्रिय: DevMode | स्रोत में सक्रिय | Mapping नहीं |
| [DJI Air 2](../src/drone_service/profiles/mavic-air-2.json) | `WM231` | पहचान; साझा प्रक्रिया | बंद: DevTool | स्रोत में बंद | मार्ग परिभाषित |
| [DJI Air 2S](../src/drone_service/profiles/air-2s.json) | `WM232` | पहचान; साझा प्रक्रिया | बंद: DevTool | स्रोत में बंद | मार्ग परिभाषित |
| [DJI Air 3](../src/drone_service/profiles/air-3.json) | `WA233` | पहचान; साझा प्रक्रिया | सक्रिय: DevMode | स्रोत में सक्रिय | मार्ग परिभाषित |
| [DJI Air 3S](../src/drone_service/profiles/air-3s.json) | `WA234` | पहचान; साझा प्रक्रिया | सक्रिय: DevMode | स्रोत में सक्रिय | मार्ग परिभाषित |
| [DJI Avata](../src/drone_service/profiles/avata.json) | `WM169` | सूची में नहीं | सक्रिय: DevMode | स्रोत में सक्रिय | मार्ग परिभाषित |
| [DJI Avata 2](../src/drone_service/profiles/avata-2.json) | `WA520` | सूची में नहीं | सक्रिय: DevMode | स्रोत में सक्रिय | मार्ग परिभाषित |
| [DJI Avata 360](../src/drone_service/profiles/avata-360.json) | `WA530` | पहचान; साझा प्रक्रिया | सक्रिय: DevMode | स्रोत में सक्रिय | Mapping नहीं |
| [DJI FPV](../src/drone_service/profiles/fpv.json) | `WM170` | सूची में नहीं | सक्रिय: DevMode | स्रोत में सक्रिय | मार्ग परिभाषित |
| [DJI Flip](../src/drone_service/profiles/flip.json) | `WA141` | पहचान; साझा प्रक्रिया | सक्रिय: DevMode | स्रोत में सक्रिय | मार्ग परिभाषित |
| [DJI Inspire 1](../src/drone_service/profiles/inspire-1.json) | `WM600` | सूची में नहीं | सक्रिय: DevMode | स्रोत में सक्रिय | Mapping नहीं |
| [DJI Inspire 1 Pro](../src/drone_service/profiles/inspire-1-pro.json) | `WM610` | सूची में नहीं | सक्रिय: DevMode | स्रोत में सक्रिय | Mapping नहीं |
| [DJI Inspire 2](../src/drone_service/profiles/inspire-2.json) | `WM620` | सूची में नहीं | सक्रिय: DevMode | स्रोत में सक्रिय | मार्ग परिभाषित |
| [DJI Inspire 3](../src/drone_service/profiles/inspire-3.json) | `WM630` | सूची में नहीं | सक्रिय: DevMode | स्रोत में सक्रिय | मार्ग परिभाषित |
| [DJI Lito 1](../src/drone_service/profiles/lito-1.json) | `WA152` | पहचान; साझा प्रक्रिया | Registry record नहीं | परियोजना के नोट्स में समर्थित | Mapping नहीं |
| [DJI Lito X1](../src/drone_service/profiles/lito-x1.json) | `WA151` | पहचान; साझा प्रक्रिया | सक्रिय: DevMode | स्रोत में सक्रिय | Mapping नहीं |
| [DJI Matrice 100](../src/drone_service/profiles/matrice-100.json) | `MAT100` | सूची में नहीं | सक्रिय: DevMode | स्रोत में सक्रिय | Mapping नहीं |
| [DJI Matrice 200](../src/drone_service/profiles/matrice-200.json) | `MAT200` | सूची में नहीं | सक्रिय: DevMode | स्रोत में सक्रिय | Mapping नहीं |
| [DJI Matrice 4T](../src/drone_service/profiles/matrice-4t.json) | `WA345T` | — | — | परियोजना के नोट्स में समर्थित | — |
| [DJI Matrice 600](../src/drone_service/profiles/matrice-600.json) | `MAT600` | सूची में नहीं | सक्रिय: DevMode | स्रोत में सक्रिय | Mapping नहीं |
| [DJI Mavic 2](../src/drone_service/profiles/mavic-2.json) | `WM240` | सूची में नहीं | बंद: DevTool | स्रोत में बंद | मार्ग परिभाषित |
| [DJI Mavic 2 Enterprise](../src/drone_service/profiles/mavic-2-enterprise.json) | `WM245` | सूची में नहीं | बंद: DevTool | स्रोत में बंद | मार्ग परिभाषित |
| [DJI Mavic 2 Enterprise (RTK)](../src/drone_service/profiles/mavic-2-enterprise-rtk.json) | `WM247` | सूची में नहीं | बंद: DevTool | स्रोत में बंद | मार्ग परिभाषित |
| [DJI Mavic 2 Enterprise Dual](../src/drone_service/profiles/mavic-2-enterprise-dual.json) | `WM246` | सूची में नहीं | बंद: DevTool | स्रोत में बंद | मार्ग परिभाषित |
| [DJI Mavic 3](../src/drone_service/profiles/mavic-3.json) | `WM260` | पहचान; साझा प्रक्रिया | सक्रिय: Joint Coarse | स्रोत में सक्रिय | मार्ग परिभाषित |
| [DJI Mavic 3 Classic](../src/drone_service/profiles/mavic-3-classic.json) | `WM2605` | पहचान; साझा प्रक्रिया | सक्रिय: Joint Coarse | स्रोत में सक्रिय | मार्ग परिभाषित |
| [DJI Mavic 3 Enterprise](../src/drone_service/profiles/mavic-3-enterprise.json) | `WM265E` | सूची में नहीं | सक्रिय: Joint Coarse | स्रोत में सक्रिय | मार्ग परिभाषित |
| [DJI Mavic 3 Multispectral](../src/drone_service/profiles/mavic-3-multispectral.json) | `WM265M` | सूची में नहीं | सक्रिय: Joint Coarse | स्रोत में सक्रिय | मार्ग परिभाषित |
| [DJI Mavic 3 Pro](../src/drone_service/profiles/mavic-3-pro.json) | `WM261` | पहचान; साझा प्रक्रिया | सक्रिय: Joint Coarse | स्रोत में सक्रिय | मार्ग परिभाषित |
| [DJI Mavic 3 Thermal](../src/drone_service/profiles/mavic-3-thermal.json) | `WM265T` | सूची में नहीं | सक्रिय: Joint Coarse | स्रोत में सक्रिय | मार्ग परिभाषित |
| [DJI Mavic 4 Pro](../src/drone_service/profiles/mavic-4-pro.json) | `WA341` | पहचान; साझा प्रक्रिया | सक्रिय: DevMode | स्रोत में सक्रिय | मार्ग परिभाषित |
| [DJI Mavic Air](../src/drone_service/profiles/mavic-air.json) | `WM230` | सूची में नहीं | बंद: DevTool | स्रोत में बंद | मार्ग परिभाषित |
| [DJI Mavic Mini](../src/drone_service/profiles/mavic-mini.json) | `WM160` | पहचान; साझा प्रक्रिया | सक्रिय: DevMode | स्रोत में बंद | मार्ग परिभाषित |
| [DJI Mavic Pro](../src/drone_service/profiles/mavic-pro.json) | `WM220` | सूची में नहीं | बंद: DevTool | स्रोत में बंद | मार्ग परिभाषित |
| [DJI Mini 2](../src/drone_service/profiles/mini-2.json) | `WM161` | पहचान; साझा प्रक्रिया | सक्रिय: DevMode | स्रोत में बंद | मार्ग परिभाषित |
| [DJI Mini 2 SE](../src/drone_service/profiles/mini-2-se.json) | `WM1615` | पहचान; साझा प्रक्रिया | सक्रिय: DevMode | स्रोत में बंद | मार्ग परिभाषित |
| [DJI Mini 3](../src/drone_service/profiles/mini-3.json) | `WM163` | पहचान; साझा प्रक्रिया | सक्रिय: DevMode | स्रोत में सक्रिय | मार्ग परिभाषित |
| [DJI Mini 3 Pro](../src/drone_service/profiles/mini-3-pro.json) | `WM162` | पहचान; साझा प्रक्रिया | बंद: DevTool | स्रोत में सक्रिय | मार्ग परिभाषित |
| [DJI Mini 4 Pro](../src/drone_service/profiles/mini-4-pro.json) | `WA140` | पहचान; साझा प्रक्रिया | सक्रिय: DevMode | स्रोत में सक्रिय | मार्ग परिभाषित |
| [DJI Mini 4K](../src/drone_service/profiles/mini-4k.json) | `WA1617` | सूची में नहीं | सक्रिय: DevMode | स्रोत में बंद | मार्ग परिभाषित |
| [DJI Mini 4K](../src/drone_service/profiles/mini-4k-wm1617.json) | `WM1617` | पहचान; साझा प्रक्रिया | Registry record नहीं | परियोजना के नोट्स में असमर्थित | Mapping नहीं |
| [DJI Mini 5 Pro](../src/drone_service/profiles/mini-5-pro.json) | `WA150` | पहचान; साझा प्रक्रिया | सक्रिय: DevMode | स्रोत में सक्रिय | मार्ग परिभाषित |
| [DJI Mini SE](../src/drone_service/profiles/mini-se.json) | `WM1605` | पहचान; साझा प्रक्रिया | सक्रिय: DevMode | स्रोत में बंद | मार्ग परिभाषित |
| [DJI Neo](../src/drone_service/profiles/neo.json) | `WA521` | पहचान; साझा प्रक्रिया | सक्रिय: DevMode | स्रोत में सक्रिय | मार्ग परिभाषित |
| [DJI Neo 2](../src/drone_service/profiles/neo-2.json) | `WA020` | पहचान; साझा प्रक्रिया | सक्रिय: DevMode | स्रोत में सक्रिय | मार्ग परिभाषित |
| [DJI Phantom 3 4K](../src/drone_service/profiles/phantom-3-4k.json) | `WM325` | सूची में नहीं | सक्रिय: DevMode | स्रोत में सक्रिय | USB मार्ग बंद |
| [DJI Phantom 3 Advanced](../src/drone_service/profiles/phantom-3-advanced-p3s.json) | `P3S` | सूची में नहीं | सक्रिय: DevMode | स्रोत में सक्रिय | USB मार्ग बंद |
| [DJI Phantom 3 Advanced](../src/drone_service/profiles/phantom-3-advanced.json) | `WM322` | सूची में नहीं | सक्रिय: DevMode | स्रोत में सक्रिय | USB मार्ग बंद |
| [DJI Phantom 3 Professional](../src/drone_service/profiles/phantom-3-professional-p3x.json) | `P3X` | सूची में नहीं | सक्रिय: DevMode | स्रोत में सक्रिय | USB मार्ग बंद |
| [DJI Phantom 3 Professional](../src/drone_service/profiles/phantom-3-professional.json) | `WM323` | सूची में नहीं | सक्रिय: DevMode | स्रोत में सक्रिय | USB मार्ग बंद |
| [DJI Phantom 3 Standard](../src/drone_service/profiles/phantom-3-standard-p3c.json) | `P3C` | सूची में नहीं | सक्रिय: DevMode | स्रोत में सक्रिय | USB मार्ग बंद |
| [DJI Phantom 3 Standard](../src/drone_service/profiles/phantom-3-standard.json) | `WM321` | सूची में नहीं | सक्रिय: DevMode | स्रोत में सक्रिय | USB मार्ग बंद |
| [DJI Phantom 4 Advanced](../src/drone_service/profiles/phantom-4-advanced.json) | `WM332` | सूची में नहीं | सक्रिय: DevMode | स्रोत में सक्रिय | USB मार्ग बंद |
| [DJI Phantom 4 Multispectral](../src/drone_service/profiles/phantom-4-multispectral.json) | `WM336` | सूची में नहीं | सक्रिय: DevMode | स्रोत में सक्रिय | USB मार्ग बंद |
| [DJI Phantom 4 Pro 2.0](../src/drone_service/profiles/phantom-4-pro-2-0.json) | `WM335` | सूची में नहीं | सक्रिय: DevMode | स्रोत में सक्रिय | USB मार्ग बंद |
| [DJI Phantom 4 Professional](../src/drone_service/profiles/phantom-4-professional.json) | `WM331` | सूची में नहीं | सक्रिय: DevMode | स्रोत में सक्रिय | USB मार्ग बंद |
| [DJI Phantom 4 RTK](../src/drone_service/profiles/phantom-4-rtk.json) | `WM334` | सूची में नहीं | सक्रिय: DevMode | स्रोत में सक्रिय | USB मार्ग बंद |
| [DJI Phantom 4 Standard](../src/drone_service/profiles/phantom-4-standard.json) | `WM330` | सूची में नहीं | सक्रिय: DevMode | स्रोत में सक्रिय | USB मार्ग बंद |
| [DJI Spark](../src/drone_service/profiles/spark.json) | `WM100` / `WM100A` | सूची में नहीं | बंद: DevTool | स्रोत में बंद | मार्ग परिभाषित |

Air 2/WM231, Air 2S/WM232, Mini 3 Pro/WM162: desktop बंद, Android पहचान/common flow। Mini 4K WA1617/WM1617 स्वतः merge नहीं। Lito 1/WA152 केवल Android record। Mavic 3 Cine केवल family set में है, अलग profile नहीं। Factory/firmware columns source state हैं; USB बंद का अर्थ सभी update विधियाँ बंद नहीं। Paths/hashes/locations [catalog](../src/drone_service/reference_catalog.json) और [calibration guide](advanced-gimbal.hi.md) में हैं।
