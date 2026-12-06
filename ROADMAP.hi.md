# रोडमैप

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/ROADMAP.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/ROADMAP.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/ROADMAP.zh.md) · **हिन्दी** · [العربية](https://github.com/aytacengin/OSDSS/blob/main/ROADMAP.ar.md)

</div>

यह क्रम है, delivery date का वादा नहीं। समर्थन reviewed evidence और योगदानकर्ताओं की उपलब्धता पर बढ़ेगा।

**पूरा आधार:** सार्वजनिक repository/GPLv3, 11 module definitions, controllers रहित 59 aircraft code profiles, offline CLI/validation/tests, पाँच-भाषा docs/forms और पहले चलने वाली language check, ASCII पहचान, निजी files बाँटे बिना local PDF/PCB index, 12 catalog languages। [पहला test run](https://github.com/aytacengin/OSDSS/actions/runs/47543513334) सफल; shared transport contracts और synthetic identity/reconnect model मौजूद हैं।

**प्रयोगात्मक integration उपलब्ध:** चुने हुए DJI Service Tool घटक source/dependency records सहित स्थानांतरित हुए। Serial/COM और LibUSB में explicit endpoint selection, bounded I/O और model query हैं; simulated drivers से परीक्षण होता है। Air 2/Air 2S camera identity read-only है; WM231 `factory.img` और WM232 `cali.img` अलग reference archives में हैं। Indexed parameter count/read/list/backup तथा metadata, acknowledgment और readback जाँच सहित एक numeric value लिखना लागू है; CLI trial profiles WM231, WM232, WM162 और WA140 हैं। WM162 reference test context में सामान्य zero-point gimbal centering लागू है, general/advanced calibration से अलग। API, selection, timeout और disconnect behavior के दस्तावेज़ तथा reproducible offline tests मौजूद हैं। [सामान्य सेवाएँ](docs/normal-services.hi.md), [Air reference files](docs/air-camera-files.hi.md)।

**अगला सत्यापन:** Exact model/firmware के अलग hardware reports जुटाएँ; OSDSS में किसी संयोजन का वास्तविक उपकरण पर सत्यापन नहीं है। भविष्य का automatic reconnect/mode-transition runtime मौजूदा offline session model से अलग लागू और सत्यापित करें। हर अतिरिक्त घटक के source, dependencies और distribution conditions स्थानांतरण से पहले देखें।

**बैटरी निदान लागू है:** CP2112/SBS read-only backend, तीन reading profiles (`sbs`, `bq40z50`, `battery-killer-reference`), अंतिम दो profiles में cell voltage पढ़ना, status की व्याख्या और स्थानीय JSON/CSV reports उपलब्ध हैं। ये profiles battery/BMS model या firmware की पहचान नहीं करतीं और hardware compatibility का प्रमाण नहीं हैं। बैटरी parameters में लिखना, Unseal और PF clearing अभी लागू नहीं हैं। [बैटरी सेवाएँ](docs/battery-service.hi.md) देखें।

**सशर्त BMS पुनः प्रारंभ लागू है:** केवल `bq40z50`, स्पष्ट पुष्टि, नई TI bq40z50-R2 पहचान/फ़र्मवेयर जाँच में मेल और पहले से उपलब्ध UNSEALED/FULL ACCESS सेवा पहुँच के साथ। सील/अज्ञात/असमर्थित स्थिति में अनुरोध नहीं भेजा जाता। एक अनुरोध भेजा जाता है, स्वचालित पुनः प्रयास नहीं; ट्रांसपोर्ट की स्वीकृति `unverified` और अनिश्चित परिणाम `unknown` रहता है। परीक्षण सिमुलेशन हैं; वास्तविक हार्डवेयर या सभी DJI बैटरियों का समर्थन प्रमाणित नहीं है और डिवाइस की बताई पहचान कस्टम फ़र्मवेयर को अलग नहीं पहचान सकती।

**बाकी मॉड्यूल:** general standard gimbal/completion evidence; लागू advanced relay क्रम के exact model/firmware और mode prerequisites का सत्यापन, निगरानी cancel से अलग device-side abort; model-specific factory enter/exit और verification; diagnostics, पूर्ण 10016 मरम्मत और repair के बाद clearing; मौजूदा parameter read/single numeric write के लिए exact model/firmware hardware validation और व्यापक metadata support; स्वतंत्र Vision/ToF; पहले firmware version फिर original package update। NFZ/altitude और FCC में supported settings/authorized interfaces पहले देखें। Board model/revision/format/rights mapping, मॉडल-विशिष्ट बैटरी सेवाओं के लिए सटीक battery/BMS/firmware mapping और hardware validation, अन्य runtime messages की translations बाकी हैं।

**पहली library release:** clean installation, स्पष्ट API/model/firmware scope, changelog, limitations और evidence, optional PCB component सहित source/library। पूरा UI और EXE बाद में बनेंगे और जाँचे जाएँगे। `0.1.0.dev0` development है, stable service release नहीं।

PCB clicks, exact net highlights, logical links, layers, search/pan/zoom पूरे हैं। Side/mirroring और अतिरिक्त formats का सत्यापन बाकी है।

Experimental advanced calibration अब Android स्रोत से आए engine और controller पर मौजूद `127.0.0.1:40007` relay का उपयोग करता है। CLI trial profiles WM231, WM232, WM162 और WA140 हैं; यह hardware support का दावा नहीं। भौतिक स्थिति के निर्देश events से आते हैं। Cancel केवल निगरानी रोकता है, device stop की पुष्टि नहीं; device-side `cancel` planned है। OSDSS में किसी model/firmware combination का hardware verification नहीं हुआ। [उन्नत कैलिब्रेशन गाइड](docs/advanced-gimbal.hi.md)।
