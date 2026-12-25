/**
 * Adds the app's unanswered questions to this Google Sheet (D-050). Setup steps are in the README.
 *
 * Paste it into the Sheet's Extensions > Apps Script, put your secret below, and deploy it as a web app.
 * Never commit a copy with the real secret.
 *
 * @OnlyCurrentDoc
 */
const SECRET = "put-your-secret-here";
const COLUMNS = ["time_utc", "question", "mission", "reason"];

function doPost(e) {
  let data;
  try {
    data = JSON.parse(e.postData.contents);
  } catch (err) {
    return reply({ ok: false, error: "not JSON" });
  }
  if (SECRET.startsWith("put-your") || data.secret !== SECRET) {
    return reply({ ok: false, error: "wrong secret" });
  }
  const sheet = SpreadsheetApp.getActiveSpreadsheet().getSheets()[0];
  if (sheet.getLastRow() === 0) sheet.appendRow(COLUMNS);
  // The leading ' keeps every value as text, so a question that starts with "=" can't run as a formula.
  if (data.row) sheet.appendRow(data.row.map((value) => "'" + value));
  return reply({ ok: true });
}

function reply(result) {
  return ContentService.createTextOutput(JSON.stringify(result)).setMimeType(ContentService.MimeType.JSON);
}
