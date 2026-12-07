# उन्नत गिम्बल कैलिब्रेशन

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/advanced-gimbal.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/advanced-gimbal.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/advanced-gimbal.zh.md) · **हिन्दी** · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/advanced-gimbal.ar.md)

</div>

Android संदर्भ में पहचाने गए 23 विमान प्रोफ़ाइल एक ही स्थिति निर्देश का उपयोग करते हैं। विमान जब खड़ी स्थिति माँगता है तब एनीमेशन नाक को ऊपर उठाना दिखाता है। दाईं तस्वीर वह स्थिति है जिसमें विमान स्थिर रखना है। प्रगति का अनुमान विमान द्वारा बताए चरणों से मिलता है। यह पूर्वावलोकन उस घटना को दोबारा चलाकर बनाया गया है।

![उन्नत कैलिब्रेशन के लिए स्थिति निर्देश](images/calibration/advanced-gimbal-hi.png)

`advanced_gimbal_service` Android संदर्भ के साझा कैलिब्रेशन क्रम को callable Python engine में लाता है। यह `gimbal_service.center_gimbal` से अलग है और **experimental है; OSDSS में किसी वास्तविक उपकरण या firmware पर सत्यापन नहीं हुआ**। यह 10016 repair नहीं करता। [मॉडल रिकॉर्ड](model-matrix.hi.md) स्रोत की पहचान, implementation और परीक्षण प्रमाण अलग रखते हैं।

## कनेक्शन का वातावरण

Android संदर्भ नियंत्रक पर पहले से उपलब्ध स्थानीय relay **`127.0.0.1:40007`** उपयोग करता है। यह पता client चलाने वाली मशीन का है; PC के COM port या सीधे USB से जुड़े drone का नहीं। साधारण PC पर command चलाने से controller relay वहाँ बन नहीं जाता। उपयुक्त स्थानीय relay वातावरण पहले से मौजूद होना चाहिए; OSDSS relay स्थापित या remote forwarding तैयार नहीं करता।

नियंत्रक यहाँ aircraft service के लिए transport मध्यस्थ है। कोई controller service profile नहीं जोड़ा गया। Engine पहले से खुले adapter से raw DUML frames लेता है; TCP envelope relay transport संभालता है। यह क्रम factory mode में स्वतः प्रवेश, mode बदलकर reconnect या अलग 40021 repair की mode शर्तों को लागू नहीं करता।

## कमांड लाइन

केवल ऊपर बताए मौजूद controller-relay वातावरण में चलाएँ। यह अलग command `--kind` या `--locator` नहीं लेती:

```bash
python -m drone_service service advanced-gimbal --profile mini-3-pro --confirm-motion --confirm-controller-relay --timeout 180
```

Android ऐप द्वारा पहचाने गए 23 ड्रोन कोड के लिए उन्नत कैलिब्रेशन उपलब्ध है। `127.0.0.1:40007` पर अधिकृत स्थानीय कंट्रोलर रिले चालू करें और उन्नत गिम्बल कैलिब्रेशन में स्थिति संबंधी निर्देशों का पालन करें। Android की सूची में Spark नहीं है। मॉडल और फ़र्मवेयर की पुष्टि वास्तविक उपकरण पर होनी बाकी है।

`--confirm-motion` भौतिक गति और `--confirm-controller-relay` जरूरी स्थानीय relay वातावरण की पुष्टि है। `--timeout` seconds में positive finite कुल अवधि है; default 180। Events तत्काल stderr पर JSON lines और अंतिम परिणाम stdout पर एक JSON object बनकर आते हैं। Exit code सफलता पर 0, असफल operation पर 3 और cancel पर 130 है। Ctrl+C केवल निगरानी रोकता है।

Relay Python standard-library socket उपयोग करता है; अतिरिक्त pip dependency नहीं चाहिए। RC-N1 के Android USB-host drivers और permission layer port नहीं हुए। स्रोत के अनुसार पहले DJI Fly बंद करें, जुड़े aircraft को सपाट, समतल और स्थिर रखें, motors बंद रखें और gimbal की गति के लिए जगह खाली रखें।

## Python API और स्थिति बदलने के निर्देश

चुने हुए aircraft का सटीक model code दें। `confirm_motion=False` या स्रोत में अनजान expected code होने पर किसी I/O से पहले `ValueError` होता है। Calibration trigger से पहले engine aircraft identity पढ़कर `expected_model` से पूरा मिलान चाहता है; यह authentication या firmware compatibility सत्यापन नहीं। Transport में bounded `read(size)` / `write(frame)` और काम करता `drain_input()` या `reset_input_buffer()` होना चाहिए; उसी connection पर साथ-साथ अन्य readers नहीं होने चाहिए।

उदाहरण context manager से मौजूद स्थानीय relay खोलता है। यह call भौतिक गति माँगता है; host को aircraft संभाल रहे व्यक्ति को निर्देश दिखाने चाहिए।

```python
from drone_service.advanced_gimbal_service import calibrate_advanced_gimbal
from drone_service.controller_relay import open_controller_relay

def report(event):
    print(event.kind, event.message, event.progress_percent)

with open_controller_relay() as transport:
    result = calibrate_advanced_gimbal(
        transport,
        expected_model="WM162",
        confirm_motion=True,
        on_event=report,
        cancelled=lambda: False,
        timeout=180.0,
    )
print(result.to_dict())
```

`on_event` को `AdvancedGimbalEvent` मिलता है, जिसके fields `kind`, `message`, `stage`, `state` और `progress_percent` हैं; अंतिम तीन आवश्यक होने पर `None` होते हैं। Events में `detecting`, `starting`, `running`, `vertical_required`, `keep_still` और `completed` हैं। `vertical_required` पर स्रोत का aircraft को vertically/up रखने का निर्देश और `keep_still` पर स्थिर रखने का निर्देश दिखाएँ। ये callbacks Android screen के निर्देशों की जगह लेते हैं। केवल event छापना aircraft को हिलाता या उसकी दिशा सत्यापित नहीं करता।

`cancelled()` और Ctrl+C केवल निगरानी बंद करते हैं। **Device Stop command नहीं भेजी जाती; cancel होने से gimbal रुकना प्रमाणित नहीं होता।** Result में `device_stop_confirmed=False` रहता है; trigger भेजा गया हो सकता है तो `calibration_may_continue` अनिश्चितता बताता है। Callback failure भी calibration जारी रहते हुए निगरानी समाप्त कर सकता है।

## परिणाम और परीक्षण

`AdvancedGimbalResult.to_dict()` में `ok`, `status`, `expected_model`, `model_code`, `trigger_sent`, `ack_received`, `ack_code`, `calibration_completed`, `device_stop_confirmed`, `calibration_may_continue`, `progress_percent`, `stage`, `state`, `message`, `elapsed_seconds` तथा raw identity/state evidence fields होते हैं। परिणाम सार्वजनिक करने से पहले पहचान संबंधी जानकारी जाँचकर छिपाएँ।

सफलता के लिए नया running state और फिर completion चाहिए। अकेला idle/completed packet, movement या vertical prompt पर्याप्त नहीं। Default कुल timeout 180 seconds है; waiting states इसे अनंत नहीं बढ़ातीं। अन्य परिणाम `cancelled`, `model_mismatch`, `identity_timeout`, `start_timeout`, `link_lost`, `movement_timeout`, `timeout`, `device_failed`, `transport_error` और `callback_error` हैं।

Offline tests simulated frames, prompts, completion, cancellation और failures जाँचते हैं; वे aircraft पर सफल calibration सिद्ध नहीं करते। CLI और callback messages फिलहाल English में हैं; यह guide पाँच भाषाओं में है।

## स्रोत पहचान और मॉडल सीमाएँ

दी गई APK `android/digitech-gimbal/inceleme/original.apk` के समान है: package `com.openfcc.advcali121v3`, version `1.21.4`, 25,060 bytes, SHA-256 `620c88c1d2c011198406a30ad9bfeb9a4b171efdd019663b631379904243d942`। वर्तमान source manifest `com.digitech.gimbal`, version `1.25.3` है; यह अलग version है, उस APK के reproducible build का प्रमाण नहीं। Python engine जाँचा गया क्रम port करता है; Android UI या APK bundle नहीं करता।

APK DEX, saved Java और current smali में 23 नाम वाले recognition entries और साझा क्रम हैं। Model branches मुख्यतः display name बदलती हैं; मूल स्रोत अज्ञात लेकिन जवाब देने वाले उपकरण पर भी आगे बढ़ सकता है। OSDSS में स्पष्ट, पहचाना गया expected code जरूरी है। ये 23 records hardware compatibility allowlist नहीं हैं; स्रोत में न होना भी incompatibility सिद्ध नहीं करता।

अलग desktop implementation Air 2, Air 2S, Mini 3 Pro सहित दस aircraft codes रोकता है; छह registered Mavic 3 codes में JointCoarse, अन्य enabled primary codes में DevMode चुनता है। Desktop के निर्णय Android relay क्रम के समर्थन का निर्णय नहीं हैं। WM265E के लिए 2026-09-03 की सफलता और WA151 के लिए 2026-09-04 की failure स्रोत के ऐतिहासिक विवरण हैं; exact firmware तथा reviewed raw logs नहीं हैं, इसलिए OSDSS verification नहीं।

Mini 4K के `WA1617` / Android `WM1617` का अंतर अनसुलझा है, automatic alias नहीं। Mini 3 Pro `WM162` desktop exclusion के बावजूद Android में पहचाना जाता है। Lito 1 `WA152` केवल Android source record है। स्रोत स्थान, hashes और method findings [reference catalog](../src/drone_service/reference_catalog.json) के `advanced_calibration_review` में हैं।
