/**
 * Free-sample backend for /learn/free/ (Google Sheet + Gmail, free).
 *
 * Setup (5 minutes):
 * 1. Create a Google Sheet named "Learn wid Uyoon leads". Extensions > Apps Script. Paste this file.
 * 2. Upload the sample file to Google Drive (NOT to the website) and copy its file ID from the share link.
 *    Put it in SAMPLE_FILE_ID below.
 * 3. Deploy > New deployment > Web app. Execute as: Me. Who has access: Anyone. Copy the /exec URL.
 * 4. Put that URL in learn/products.json -> settings.free_sample_endpoint and rebuild the pages.
 *
 * Each sign-up adds a row (time, name, email, consent, ref code, UTM, page) and emails the sample as an attachment.
 */
var SAMPLE_FILE_ID = 'PASTE_DRIVE_FILE_ID_HERE';
var FROM_NAME = 'Learn wid Uyoon';

function doPost(e) {
  var p = (e && e.parameter) || {};
  var name = String(p.name || '').slice(0, 80).trim();
  var email = String(p.email || '').slice(0, 120).trim();
  if (!name || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email) || p.consent !== 'yes') {
    return ContentService.createTextOutput('invalid');
  }
  var sheet = SpreadsheetApp.getActiveSpreadsheet().getSheets()[0];
  if (sheet.getLastRow() === 0) sheet.appendRow(['Time', 'Name', 'Email', 'Consent', 'Ref', 'UTM', 'Page']);
  // Stop repeat sends to the same email within a day.
  var recent = sheet.getRange(Math.max(2, sheet.getLastRow() - 200), 3, Math.min(200, Math.max(1, sheet.getLastRow() - 1)), 1).getValues();
  var already = recent.some(function (r) { return String(r[0]).toLowerCase() === email.toLowerCase(); });
  sheet.appendRow([new Date(), name, email, 'yes', p.ref || '', p.utm || '', p.page || '']);
  if (!already) {
    var file = DriveApp.getFileById(SAMPLE_FILE_ID);
    MailApp.sendEmail({
      to: email,
      name: FROM_NAME,
      replyTo: 'support@utplgroup.com',
      subject: 'आपका फ़्री सैंपल: 10 हिंदी AI प्रॉम्प्ट्स | Your free sample',
      htmlBody: 'नमस्ते ' + name + ',<br><br>आपका फ़्री सैंपल इस ईमेल के साथ है। पूरी किताब और कोर्स देखें: ' +
        '<a href="https://tech.utplgroup.com/learn/">tech.utplgroup.com/learn</a><br><br>' +
        'Learn wid Uyoon · a brand of Unifair Trading Pvt Ltd<br>' +
        '<small>Don\'t want these emails? Reply "unsubscribe".</small>',
      attachments: [file.getBlob()]
    });
  }
  return ContentService.createTextOutput('ok');
}
