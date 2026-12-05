# लाइब्रेरी रिलीज़

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/releases.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/releases.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/releases.zh.md) · **हिन्दी** · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/releases.ar.md)

</div>

Source और Python library जारी होंगे, optional native PCB घटक सहित; पूरा desktop app/EXE नहीं है। हर बदलाव और release से पहले language check चलाकर प्रभावित पाँचों पाठ अपडेट करें।

विकास में CHANGELOG का `Unreleased` उपयोग करें। एक संगत, tested increment बनने पर release करें; हर commit पर जरूरी नहीं। शुरुआती `0.x` API बदल सकती है, स्पष्ट बताएँ। Clean installation, offline suite, bundled profiles/translations, docs examples और tag होने वाला exact commit जाँचें। Hardware claims को अलग model/firmware evidence चाहिए।

Release notes में version, ठोस बदलाव, implemented features का scope, device/firmware और evidence (या अभी hardware operations नहीं), offline run/platform links, अलग hardware reports, known limitations/untested environments, upgrade के API/config बदलाव और contributors दें।

Source snapshot को tested firmware package न कहें। GitHub का automatic ZIP repository files का archive है, executable application नहीं।
