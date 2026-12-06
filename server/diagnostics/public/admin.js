"use strict";
// Administrator token stays in this page's memory; never in URLs or browser storage.
const words = {
  en: {title:"Diagnostics",description:"Installation activity and service observations",token:"Administrator token",connect:"Connect",disconnect:"Disconnect",memory:"The token is kept only while this page is open. No reports load before you connect.",model:"Model",firmware:"Firmware",status:"Status",all:"All",failed:"Failed",unverified:"Unverified",success:"Success reported",cancelled:"Cancelled",country:"Country",city:"City",errorType:"Error type",refresh:"Refresh",events:"Operation events",installations:"Installations",groups:"Model / firmware summary",previous:"Previous",next:"Next",evidence:"Client reports are unverified observations. A success report does not prove hardware compatibility. Location is user-entered; active means a heartbeat within 24 hours.",active:"Active · 24 h",countries:"Countries",failures:"Failed reports",unverifiedCount:"Unverified reports",reports:"Reports",time:"Received at",operation:"Operation",computer:"Computer",error:"Error evidence",first:"First seen",last:"Last seen",activeCol:"Active · 24 h",version:"App version",unknown:"Not provided",empty:"No matching records",loading:"Loading…",unauthorized:"The administrator token was rejected.",problem:"The request failed. Check the endpoint and server configuration.",required:"Enter the administrator token.",disconnected:"Disconnected; displayed records cleared.",loaded:"Loaded",page:"Page",yes:"Yes",no:"No"},
  tr: {title:"Tanılama",description:"Kurulum kullanımı ve servis gözlemleri",token:"Yönetici anahtarı",connect:"Bağlan",disconnect:"Bağlantıyı kes",memory:"Anahtar yalnız bu sayfa açıkken bellekte tutulur. Bağlanmadan rapor yüklenmez.",model:"Model",firmware:"Firmware",status:"Durum",all:"Tümü",failed:"Başarısız",unverified:"Doğrulanmadı",success:"Başarı bildirildi",cancelled:"İptal edildi",country:"Ülke",city:"Şehir",errorType:"Hata türü",refresh:"Yenile",events:"İşlem kayıtları",installations:"Kurulumlar",groups:"Model / firmware özeti",previous:"Önceki",next:"Sonraki",evidence:"İstemci raporları doğrulanmamış gözlemlerdir. Başarı bildirimi donanım uyumluluğunu kanıtlamaz. Konumu kullanıcı yazar; aktif, son 24 saatte kalp atışı alınması demektir.",active:"Aktif · 24 saat",countries:"Ülkeler",failures:"Başarısız raporlar",unverifiedCount:"Doğrulanmayan raporlar",reports:"Raporlar",time:"Alınma zamanı",operation:"İşlem",computer:"Bilgisayar",error:"Hata ayrıntıları",first:"İlk görülme",last:"Son görülme",activeCol:"Aktif · 24 saat",version:"Uygulama sürümü",unknown:"Belirtilmedi",empty:"Eşleşen kayıt yok",loading:"Yükleniyor…",unauthorized:"Yönetici anahtarı kabul edilmedi.",problem:"İstek başarısız. Adresi ve sunucu yapılandırmasını kontrol edin.",required:"Yönetici anahtarını girin.",disconnected:"Bağlantı kesildi; görüntülenen kayıtlar temizlendi.",loaded:"Yüklendi",page:"Sayfa",yes:"Evet",no:"Hayır"},
  zh: {title:"诊断",description:"安装活跃情况与服务观察记录",token:"管理员令牌",connect:"连接",disconnect:"断开",memory:"令牌仅在本页打开时保存在内存中。连接前不会加载报告。",model:"机型",firmware:"固件",status:"状态",all:"全部",failed:"失败",unverified:"未验证",success:"报告成功",cancelled:"已取消",country:"国家",city:"城市",errorType:"错误类型",refresh:"刷新",events:"操作记录",installations:"安装记录",groups:"机型／固件汇总",previous:"上一页",next:"下一页",evidence:"客户端报告是未经验证的观察记录。成功报告不证明硬件兼容性。位置由用户填写；活跃表示24小时内收到心跳。",active:"活跃 · 24小时",countries:"国家数",failures:"失败报告",unverifiedCount:"未验证报告",reports:"报告数",time:"接收时间",operation:"操作",computer:"计算机",error:"错误详情",first:"首次出现",last:"最后出现",activeCol:"活跃 · 24小时",version:"应用版本",unknown:"未提供",empty:"无匹配记录",loading:"正在加载…",unauthorized:"管理员令牌被拒绝。",problem:"请求失败。请检查地址和服务器配置。",required:"请输入管理员令牌。",disconnected:"已断开，显示的记录已清除。",loaded:"已加载",page:"页",yes:"是",no:"否"},
  hi: {title:"निदान",description:"इंस्टॉलेशन गतिविधि और सेवा अवलोकन",token:"प्रशासक टोकन",connect:"जोड़ें",disconnect:"कनेक्शन हटाएँ",memory:"टोकन केवल इस पेज के खुले रहने तक मेमोरी में रहता है। जुड़ने से पहले रिपोर्ट लोड नहीं होतीं।",model:"मॉडल",firmware:"फ़र्मवेयर",status:"स्थिति",all:"सभी",failed:"विफल",unverified:"अपुष्ट",success:"सफलता की रिपोर्ट",cancelled:"रद्द",country:"देश",city:"शहर",errorType:"त्रुटि प्रकार",refresh:"ताज़ा करें",events:"कार्रवाई रिकॉर्ड",installations:"इंस्टॉलेशन",groups:"मॉडल / फ़र्मवेयर सारांश",previous:"पिछला",next:"अगला",evidence:"क्लाइंट रिपोर्ट अपुष्ट अवलोकन हैं। सफलता की रिपोर्ट हार्डवेयर संगतता का प्रमाण नहीं है। स्थान उपयोगकर्ता भरता है; सक्रिय का मतलब 24 घंटे के भीतर हार्टबीट मिलना है।",active:"सक्रिय · 24 घंटे",countries:"देश",failures:"विफल रिपोर्ट",unverifiedCount:"अपुष्ट रिपोर्ट",reports:"रिपोर्ट",time:"प्राप्त समय",operation:"कार्रवाई",computer:"कंप्यूटर",error:"त्रुटि विवरण",first:"पहली बार देखा",last:"अंतिम बार देखा",activeCol:"सक्रिय · 24 घंटे",version:"ऐप संस्करण",unknown:"नहीं दिया गया",empty:"कोई मिलते रिकॉर्ड नहीं",loading:"लोड हो रहा है…",unauthorized:"प्रशासक टोकन अस्वीकार हुआ।",problem:"अनुरोध विफल। पता और सर्वर कॉन्फ़िगरेशन जाँचें।",required:"प्रशासक टोकन दर्ज करें।",disconnected:"कनेक्शन हटा दिया; दिखाए रिकॉर्ड साफ़ हुए।",loaded:"लोड हुआ",page:"पृष्ठ",yes:"हाँ",no:"नहीं"},
  ar: {title:"التشخيص",description:"نشاط التثبيت وملاحظات الصيانة",token:"رمز المسؤول",connect:"اتصال",disconnect:"قطع الاتصال",memory:"يبقى الرمز في الذاكرة أثناء فتح هذه الصفحة فقط. لا تُحمّل التقارير قبل الاتصال.",model:"الطراز",firmware:"البرنامج الثابت",status:"الحالة",all:"الكل",failed:"فشل",unverified:"غير متحقق",success:"أُبلغ عن نجاح",cancelled:"ملغى",country:"البلد",city:"المدينة",errorType:"نوع الخطأ",refresh:"تحديث",events:"سجلات العمليات",installations:"عمليات التثبيت",groups:"ملخص الطراز والبرنامج الثابت",previous:"السابق",next:"التالي",evidence:"تقارير العميل ملاحظات غير متحققة. تقرير النجاح لا يثبت توافق العتاد. يُدخل المستخدم الموقع؛ والنشط يعني وصول إشارة نشاط خلال 24 ساعة.",active:"نشط · 24 ساعة",countries:"البلدان",failures:"تقارير الفشل",unverifiedCount:"تقارير غير متحققة",reports:"التقارير",time:"وقت الاستلام",operation:"العملية",computer:"الحاسوب",error:"تفاصيل الخطأ",first:"أول ظهور",last:"آخر ظهور",activeCol:"نشط · 24 ساعة",version:"إصدار التطبيق",unknown:"غير محدد",empty:"لا سجلات مطابقة",loading:"جارٍ التحميل…",unauthorized:"رُفض رمز المسؤول.",problem:"فشل الطلب. تحقق من العنوان وإعداد الخادم.",required:"أدخل رمز المسؤول.",disconnected:"قُطع الاتصال ومُسحت السجلات المعروضة.",loaded:"تم التحميل",page:"الصفحة",yes:"نعم",no:"لا"}
};
let language = "tr", token = "", offset = 0, cached = null, busy = false, generation = 0, noticeKey = "", noticeDetail = "";
const byId = id => document.getElementById(id);
const label = key => words[language][key];
const shown = value => value === null || value === undefined || value === "" ? label("unknown") : String(value);
function notice(key, detail = "") {
  noticeKey = key; noticeDetail = detail;
  byId("notice").textContent = key ? label(key) + (detail ? " · " + detail : "") : "";
}
function table(id, headings, rows) {
  const target = byId(id); target.replaceChildren();
  const head = document.createElement("thead"), headRow = document.createElement("tr");
  for (const heading of headings) { const cell = document.createElement("th"); cell.textContent = label(heading); headRow.append(cell); }
  head.append(headRow); target.append(head);
  const body = document.createElement("tbody");
  for (const row of rows) {
    const tr = document.createElement("tr");
    for (const value of row) {
      const td = document.createElement("td");
      if (value instanceof Node) td.append(value); else td.textContent = shown(value);
      if (["failed","unverified","success"].includes(value)) { td.className = value; td.textContent = label(value); }
      tr.append(td);
    }
    body.append(tr);
  }
  if (!rows.length) { const row = document.createElement("tr"), cell = document.createElement("td"); cell.colSpan = headings.length; cell.textContent = label("empty"); row.append(cell); body.append(row); }
  target.append(body);
}
function errorDetails(event) {
  if (!event.error) return null;
  const details = document.createElement("details"), summary = document.createElement("summary"), text = document.createElement("pre");
  summary.textContent = shown(event.error.type); text.textContent = JSON.stringify(event.error, null, 2);
  details.append(summary, text); return details;
}
function render() {
  document.documentElement.lang = language; document.documentElement.dir = language === "ar" ? "rtl" : "ltr";
  document.title = "OSDSS · " + label("title");
  document.querySelectorAll("[data-word]").forEach(element => { element.textContent = label(element.dataset.word); });
  notice(noticeKey, noticeDetail);
  byId("counts").replaceChildren();
  if (!cached) { ["events","installations","groups"].forEach(id => byId(id).replaceChildren()); byId("page").textContent = ""; return; }
  const [summary, events, installations] = cached;
  for (const [key, name] of [["installation_count","installations"],["active_24h","active"],["country_count","countries"],["report_count","reports"],["failed_reports","failures"],["unverified_reports","unverifiedCount"]]) {
    const card = document.createElement("div"), amount = document.createElement("strong"), caption = document.createElement("span");
    card.className = "count"; amount.textContent = shown(summary[key]); caption.textContent = label(name); card.append(amount,caption); byId("counts").append(card);
  }
  table("events", ["time","model","firmware","operation","status","computer","country","city","error"], events.events.map(row => [row.received_at,row.event.model_name || row.event.model_code,row.event.firmware_version,row.event.operation,row.event.status,row.computer_name,row.country,row.city,errorDetails(row.event)]));
  table("installations", ["computer","country","city","first","last","activeCol","version"], installations.installations.map(row => [row.computer_name,row.country,row.city,row.first_seen,row.last_seen,label(row.active_24h ? "yes" : "no"),row.app_version]));
  table("groups", ["model","firmware","status","errorType","reports"], summary.groups.map(row => [row.model_code,row.firmware_version,row.status,row.error_type,row.report_count]));
  byId("page").textContent = label("page") + " " + (offset / 50 + 1);
}
function controls() {
  document.querySelectorAll("button").forEach(button => { button.disabled = busy; });
  byId("previous").disabled = busy || !token || offset === 0;
  byId("next").disabled = busy || !token || !cached || cached.every((result, index) => (index === 0 ? result.groups : index === 1 ? result.events : result.installations).length < 50);
}
async function refresh(reset = false) {
  if (busy) return;
  if (!token) { notice("required"); return; }
  if (reset) offset = 0;
  const current = ++generation; busy = true; controls(); notice("loading");
  const filters = new URLSearchParams();
  for (const [key,value] of new FormData(byId("filters"))) if (String(value).trim()) filters.set(key, String(value).trim());
  filters.set("limit", "50"); filters.set("offset", String(offset));
  try {
    const result = await Promise.all(["summary","events","installations"].map(async view => {
      const endpoint = new URL("diagnostics", location.href), query = new URLSearchParams(filters); query.set("view",view); endpoint.search = query.toString();
      const response = await fetch(endpoint, {headers:{Authorization:"Bearer " + token}, cache:"no-store", credentials:"omit", redirect:"error"});
      if (!response.ok) throw new Error(response.status === 401 ? "unauthorized" : "problem");
      return response.json();
    }));
    if (current !== generation) return;
    cached = result; render(); notice("loaded", result[0].server_timestamp);
  } catch (error) {
    if (current === generation) { cached = null; render(); notice(error.message === "unauthorized" ? "unauthorized" : "problem"); }
  } finally { if (current === generation) { busy = false; controls(); } }
}
byId("access").addEventListener("submit", event => { event.preventDefault(); token = byId("token").value.trim(); byId("token").value = ""; refresh(true); });
byId("disconnect").addEventListener("click", () => { generation++; token = ""; byId("token").value = ""; cached = null; busy = false; offset = 0; render(); controls(); notice("disconnected"); });
byId("filters").addEventListener("submit", event => { event.preventDefault(); refresh(true); });
byId("previous").addEventListener("click", () => { offset = Math.max(0, offset - 50); refresh(); });
byId("next").addEventListener("click", () => { offset += 50; refresh(); });
byId("language").addEventListener("change", event => { language = event.target.value; render(); controls(); });
render(); controls();
