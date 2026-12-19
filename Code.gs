/* حراير - واجهة المزامنة مع Google Sheets
   1) الصق هذا الملف كاملاً في Apps Script (استبدل الكود القديم).
   2) Deploy > Manage deployments > Edit (القلم) > Version: New version > Deploy  (يبقى الرابط نفسه).
   3) Execute as: Me  |  Who has access: Anyone */
const KEY = "CHANGE_ME_12345";   // غيّره، وغيّر نفس القيمة في index.html
const SS_ID = "";                // اتركه فارغاً إذا كان السكربت داخل ملف الشيت، وإلا ضع معرّف الملف

const CFG = {
  orders: { name: "الطلبات", head: ["id","التاريخ","المتجر","الاسم","الهاتف","المحافظة","المنطقة","عدد القطع","المبلغ","الحالة","json"],
    row: r => [r.id, r.date, r.store, r.name, r.phone, r.prov, r.region, (r.pieces||[]).length, r.price, r.status] },
  prices: { name: "الأسعار", head: ["id","الموديل","السعر","json"], row: r => [r.id, r.model, r.price] },
  stock:  { name: "المخزن", head: ["id","المتجر","الموديل","اللون","القياس","المتوفر","json"], row: r => [r.id, r.store, r.model, r.color, r.size, r.avail] }
};
function ss_() { return SS_ID ? SpreadsheetApp.openById(SS_ID) : SpreadsheetApp.getActiveSpreadsheet(); }
function sheet_(k) {
  const c = CFG[k], ss = ss_(); let s = ss.getSheetByName(c.name);
  if (!s) { s = ss.insertSheet(c.name); s.getRange(1,1,1,c.head.length).setValues([c.head]).setFontWeight("bold"); s.setFrozenRows(1); s.setRightToLeft(true); }
  return s;
}
function out_(o) { return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON); }
function doGet() { return out_({ ok: true, msg: "harayer api" }); }
function doPost(e) {
  const lock = LockService.getScriptLock();
  try {
    const b = JSON.parse(e.postData.contents);
    if (b.key !== KEY) return out_({ ok: false, error: "bad key" });
    lock.waitLock(20000);
    if (b.action === "pull") {
      const res = { ok: true };
      Object.keys(CFG).forEach(k => {
        const s = sheet_(k), n = s.getLastRow();
        res[k] = n < 2 ? [] : s.getRange(2, CFG[k].head.length, n - 1, 1).getValues()
          .map(x => { try { return JSON.parse(x[0]); } catch (_) { return null; } }).filter(Boolean);
      });
      return out_(res);
    }
    const c = CFG[b.sheet]; if (!c) return out_({ ok: false, error: "bad sheet" });
    const s = sheet_(b.sheet), n = s.getLastRow();
    const ids = n < 2 ? [] : s.getRange(2, 1, n - 1, 1).getValues().map(x => String(x[0]));
    if (b.action === "upsert") {
      (b.rows || []).forEach(r => {
        if (JSON.stringify(r).length > 49000) delete r.img;       // حد الخلية 50 ألف حرف
        const vals = c.row(r).concat([JSON.stringify(r)]), i = ids.indexOf(String(r.id));
        if (i >= 0) s.getRange(i + 2, 1, 1, vals.length).setValues([vals]);
        else { s.appendRow(vals); ids.push(String(r.id)); }
      });
      return out_({ ok: true });
    }
    if (b.action === "remove") { const i = ids.indexOf(String(b.id)); if (i >= 0) s.deleteRow(i + 2); return out_({ ok: true }); }
    return out_({ ok: false, error: "bad action" });
  } catch (err) { return out_({ ok: false, error: String(err) }); }
  finally { try { lock.releaseLock(); } catch (_) {} }
}
