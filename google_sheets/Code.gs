// Paste into your Google Sheet: Extensions > Apps Script.
// Project Settings > Script properties: add SECRET (a long random text).
// Deploy > New deployment > Web app: Execute as "Me", access "Anyone".
const HEADERS = {
  Students: ["Student ID", "Full name", "Program", "Department", "Campus", "Approved"],
  Nominees: ["Number", "Full name", "Campus", "Program", "Department", "Qualities"],
};

function doPost(e) {
  const data = JSON.parse(e.postData.contents);
  const secret = PropertiesService.getScriptProperties().getProperty("SECRET");
  if (!secret || data.secret !== secret || !HEADERS.hasOwnProperty(data.tab)) {
    return ContentService.createTextOutput("no");
  }
  const lock = LockService.getScriptLock();
  lock.waitLock(20000);
  try {
    const book = SpreadsheetApp.getActiveSpreadsheet();
    let sheet = book.getSheetByName(data.tab);
    if (!sheet) {
      sheet = book.insertSheet(data.tab);
      sheet.appendRow(HEADERS[data.tab]);
    }
    // Stop typed text from running as a spreadsheet formula.
    const row = data.row.map((v) => (/^[=+\-@]/.test(v) ? "'" + v : v));
    const ids = sheet.getDataRange().getDisplayValues().map((r) => r[0]);
    const found = ids.indexOf(String(data.row[0]));
    const line = found > 0 ? found + 1 : sheet.getLastRow() + 1;
    sheet.getRange(line, 1, 1, row.length).setNumberFormat("@").setValues([row]);
  } finally {
    lock.releaseLock();
  }
  return ContentService.createTextOutput("ok");
}
