# Fyno HR: Onboarding Form, Agreements, PF Addition, Offer Letters and E-signing

**Send the onboarding form from the app → the employee fills it in → they appear in the app → click Generate → enter CTC, notice period and other terms → download the PDF or send it for signature.**

Onboarding: use the app's built-in form, or your Google Form (responses sync in from the Google Sheet through the Apps Script). Emails go through the Google Sheet script or a linked Gmail account. E-signing and Form 11 uploads happen on the app's own pages (at its public address); signed PDFs are also saved in Google Drive when the Sheet is connected.

The PDF is made from the company's own agreement ("agreement 1.docx"), with the Fyno letterhead, clauses, numbering and layout unchanged.

## What's in the app (5 Nov 2026)

- **Home:** to-dos at a glance (agreements to make, signatures pending, forms not filled, Form 11 and PF), quick actions, who's joining soon, and recent activity.
- **Search:** type in the search box at the top of the left menu (or press **/**) to find any employee, offer letter, Form 11, signature or sent form. Use the arrow keys and Enter to open a result.
- **Person page:** click a name to see everything about that person: an onboarding progress bar, all documents (agreement, offer, signed PDFs, Form 11, PF), their details (PAN/Aadhaar partly hidden), the emails sent and **notes** from the team.
- **Activity log** (admins): who generated, sent, signed or downloaded what, and when. You can filter it.
- **Light / dark mode:** use the switch at the bottom of the menu. It's remembered for each user.
- **Look and feel:** Inter font, left menu with counts, loading spinners on buttons (so nothing gets clicked twice), messages you can close, and clickable table rows.

## Start the app (Windows)

1. Install **Python 3.10+** from python.org. On the first screen of the installer, tick **"Add python.exe to PATH"**.
2. For PDFs, you need **LibreOffice** (free, libreoffice.org) *or* **Microsoft Word** on the computer.
3. Extract the zip (right-click → *Extract All*). Open the `hr-automation` folder and double-click **`run_windows.bat`**.
   - The first run takes 1–3 minutes.
   - Your browser then opens **http://127.0.0.1:5050**.
   - Keep the black window open while you use the app.
4. On the first visit, create your admin login.

## One-time setup

1. **Google Sheet + Apps Script (Google Form responses, emails, Drive copies):** follow `google_sheet_connector/SETUP.txt`: paste the script into the sheet's **Extensions → Apps Script**, deploy it as a **Web app**, copy the URL, get the key from **Fyno HR → Connect HR app**, then in **Settings → Onboarding Google Sheet** paste both and click **Save and test**. Check the column matching. New Google Form responses then appear in Agreements automatically (on opening the page, with **Refresh from form**, and every few minutes).
2. **Email:** sent through the Google Sheet script by default. Optional: **Settings → Advanced** to send from a Gmail / Google Workspace account with an App Password.
3. **Onboarding form:** in **Settings → Onboarding form email**, choose **Form to send**: the built-in form (private link per person, with document uploads) or your Google Form (paste its link).
4. **Public address:** set **App's public address** (e.g. https://hr.fyno.io). Built-in form, signing and Form 11 links point there, so the app must be on the company server for outsiders to open them.
5. **Team access:** rishi@fyno.io is the owner and only admin; add colleagues (view-only) in **Team access**.

## Making an agreement

1. On **Employees**, click **Generate** next to the person.
2. Fill in the form:
   - **Annual CTC.** The salary break-up (Annexure B) is calculated automatically from the CTC band.
   - **Terms:** notice period, probation, probation extension, agreement date, work location and ESOP. Duties are optional.
   - **Employee details** come from the onboarding form and are folded away. Open that section to check or correct them.
3. Click **Generate PDF**, then **Download PDF**.
4. To change anything later, click **Regenerate**. The previous CTC and terms are filled in for you.

Generation is blocked, with the fields highlighted, if anything required is missing or invalid. It's also blocked if the result would contain a blank placeholder or changed clause wording.

## Send Onboarding Form (tab)

1. Enter the new employee's name and personal email (and CC if needed).
2. Click **Send onboarding form**. They get an email with a button that opens their private onboarding form in the app.
3. When they submit it, they appear in **Agreements** straight away. Their person page shows all their details and the uploaded Aadhaar copy, PAN copy and photo (View / Download).

The **Sent** list shows **Filled ✓** once they've submitted, and has a **Send reminder** button for anyone who hasn't. You can change the sender name, reply-to address, subject, message and "Always CC" in **Settings → Onboarding form email**.

**Where the answers are saved:** in the app's own database (`data/hr.sqlite3`, encrypted) and the uploaded files in `data/files` (encrypted). Back up the whole `data` folder, including `secret.key`.

## PF Addition (tab)

This tab lists everyone from the onboarding form who isn't in a PF file yet. Each person is marked **Complete ✓**, or shows which details are missing.

1. **Fill gaps.** Click **Fill missing** or **Edit** to complete or correct anyone's details.
2. **Confirm Part of EPS.** The app suggests Yes or No for each person:
   - **Yes** if they were an EPS member in their previous job.
   - **For people new to EPS,** it decides from their Basic salary (from their agreement CTC) against the ₹15,000 limit.
   - **You confirm** the choice before downloading. Check the rule with your PF consultant.
3. **Download.** Tick the employees and click **Download PF Excel**. You get your own PF addition sheet with the same 13 columns and header:
   - Dates are DD/MM/YYYY.
   - Aadhaar, UAN and mobile are saved as text.
   - "Same as permanent" for current address uses the permanent address.
   - Anything still missing is blank and highlighted yellow.

Previous PF files stay listed so you can download them again. People already exported drop off the default list.

## E-signing (Signatures tab)

1. On a generated agreement or offer letter, click **✍ Send for signature**.
   - Check the two emails: the company signatory (Ashish or Aniketh) and the employee/candidate. Add up to 5 people in CC.
2. **Each signer gets a private link by email** to the app's signing page. They read the pages and draw or type a signature. CC people get a copy straight away.
3. **The app finishes the PDF** once everyone has signed:
   - It places the signatures in the signature spaces.
   - It adds a **signature certificate** page: who signed, when they opened and signed, the email each link went to, IP address, device and document fingerprint.
   - It keeps the signed PDF in the app (Signatures tab and the person's page) and emails it to the signers, CC and the HR email account.
4. **Sign here now in the app (optional):** choose "Sign here now" for the company signatory. Only the employee/candidate then gets an email link.
5. **Already signed and sealed:** if you placed the company signature and seal with **✒ Signature / seal**, only the employee/candidate signs.
6. **Any other PDF:** on the Signatures tab, click **+ Upload a PDF to sign**, click where each person signs, add their name and email, and send.
7. **Signatures tab:** the status of everything sent (link sent, opened, signed), with Remind, Cancel, **Signed PDF** and **✉ Email**.

**Emailing any document:** offer letters, experience letters, agreements, letterhead documents and signed PDFs have a **✉ Email** button: enter To, CC and a message, and the PDF is attached.

## Form 11 (tab)

1. **Send:** enter the employee's email. The name fills in if they did the onboarding form; otherwise type it. Click **Send Form 11**.
2. **Employee:** gets an email with the blank Form 11 attached and an **Upload signed Form 11** button that opens the app's upload page. They fill it in, sign it, and upload it as a PDF or photos of the pages.
3. **You get it:** the tab shows **Signed copy received** with a **Download** (one PDF).
4. **Got it by email or on paper?** Use **Upload a signed Form 11** (or **Upload for them** on a pending row) to save it yourself.
5. **Waiting rows** have Remind and Cancel buttons.

**Legal note:** the signer is identified by the personal link sent to their email (no extra code). That's common for employment documents, but it's weaker evidence than Aadhaar eSign or a digital signature certificate under Indian law. Check with your legal advisor if needed.

## Offer letters (separate tab)

Offer letters aren't linked to the onboarding form or the employee list.

1. Open the **Offer Letters** tab.
2. Enter:
   - the candidate's name
   - designation
   - team (default: Technology)
   - base annual CTC
3. Under **Compensation details**, add one row per extra (Joining Bonus, One-time Bonus, Variable Pay, ESOP Eligibility, or type your own) with a comment. Each row prints under the CTC line as "<Component>: <comment>". Click **+ Add row** for more, **✕** to remove. Leave it empty if there are no extras.
4. Click **Generate offer letter PDF**.

The letter uses the company offer letter (`template_source/offer_letter_original.docx`):

- **Unchanged:** the letterhead, wording, notes, signature and acceptance page.
- **Heading:** shows "Offer Letter" instead of "Employment Agreement".
- **Acceptance page:** only Candidate Signature and Name, with space to sign (no Date of Joining).
- **Amounts:** print as "INR 18,00,000".
- **No extras:** if you add no compensation rows, only the CTC line appears.

Every page has a **← Back** link at the top.

Past offer letters are listed on the same page, so you can download them again.

## Salary structures (by CTC)

| CTC band | Components in Annexure B |
|---|---|
| Below ₹10 lakh | Basic 40% of CTC · HRA 75% of Basic · Conveyance ₹3,333/month · Special Allowance (balance) · PF - Employer Contribution ₹3,000/month |
| ₹10 lakh and above | Basic 40% of CTC · HRA 75% of Basic · Children Education ₹3,000/month · Children Hostel ₹9,000/month · Special Allowance (balance) · PF - Employer Contribution ₹3,000/month |

**PF:** both the employer's ₹3,000/month and the employee's ₹3,000/month are within the CTC and come out of the salary. Under **Total CTC**, Annexure B shows "Less: Employer PF", "Less: Employee PF" and **Net Take-Home (before tax)** = CTC − ₹6,000/month.

To change these, edit `DEFAULT_STRUCTURES` in `modules/agreements/compensation.py`, or ask Claude to change it.

## Team access (company server)

To let your team use the app from their own computers, IT runs it on a company server. Everything they need is in **`deploy/SERVER_SETUP.md`**: Docker setup, HTTPS, moving your existing data, backups and updates.
- **Owner:** rishi@fyno.io is the only admin. If that account is removed or deleted, the whole app locks for everyone.
- **Team access** (left menu, owner only): add each colleague's email. They get an invite email to set their password and then sign in with their email. They get **view-only** access: they can view and download, but not send emails or change anything. Only people on this list can sign in, and **Remove access** blocks someone immediately.
- They open the company link (e.g. https://hr.fyno.io) in Chrome or Edge. Nothing to install.
- People change their own password by clicking their name at the bottom of the menu, or use **Forgot password?** on the sign-in page.

## Experience Letters (tab)

1. Pick the employee from the list. This fills in name, designation, joining date and Mr./Ms. You can also type everything yourself.
2. Enter the **Employee ID**, **Worked from**, **Worked to** (last working day) and **Date of leaving**, which is printed as the letter's "Date". Location defaults to Bangalore.
3. Click **Generate experience letter PDF**.

The letter is the company Experience Certificate (`template_source/experience_letter_original.docx`):
- **Unchanged:** the letterhead, watermark, wording and signature block (Aniketh Jain, Chief Executive Officer).
- **Filled in:** the date, employee ID, name, location, Mr./Ms., he/she, dates worked and designation.

**✍ Get it signed:** only Aniketh signs, either in the app or through an emailed link. The signed PDF is kept in the app and emailed to the employee and anyone in CC.

## Letterhead (tab)

Upload any **Word (.docx), PDF, JPG or PNG** document and download it as a PDF on the Fyno letterhead (`template_source/letterhead_original.docx`: company address, logo and teal line at the top of every page).
- **Word:** the document's own header is removed and its text is laid out again below the letterhead, so long documents run onto more pages.
- **PDF / photos:** each page is placed below the letterhead, trimmed of empty margins and shrunk only if needed.
- From the result you can **Download PDF** or **✍ Get it signed**, which opens it in Signatures so you can place signers.

## Signatures & seals (Admin → Signatures & seals)

- **Add once:** upload each signature or seal (photo or scan on white paper is fine). The white background is removed automatically. Name it, e.g. "Aniketh Jain - signature + seal".
- **Experience letters:** choose which signature and seal to use. Every new letter gets them above "Aniketh Jain" (untick the box to skip). **✒ Adjust signature / seal** moves them for a single letter.
- **Offer letters, agreements and experience letters:** **✒ Signature / seal** on the document's page (and on each list row) opens the same drag-and-drop editor. When you then click **✍ Send for signature** on an agreement or offer that already has the company signature and seal, choose **Already signed and sealed**: only the employee/candidate gets a signing link, and the company email gets the signed copy.
- **Letterhead documents:** **✒ Add signature / seal** opens the page. Click a signature or seal to add it, **drag** it into place, resize it with the slider, and click **Save**. The original is kept, so you can change it later.

## Privacy

- **Login required.** Only people added in **Team access** can sign in, each with their own email and password.
- **Your server.** The app runs on this computer or your company server. If the Google Sheet is connected, form responses come from it and signed PDFs are also copied to your Google Drive.
- **Encrypted.** PAN, Aadhaar, addresses and generated PDFs are stored encrypted.
- **Where your data lives:** `%LOCALAPPDATA%\FynoHR\data`, outside the app folder. Every new version of the app uses it automatically. You never need to set up or link anything again after an update.
- **Back up `%LOCALAPPDATA%\FynoHR\data\secret.key`.** Without it, stored records can't be opened.
- **Updating:** extract the new zip anywhere and run `run_windows.bat`.
  - Your logins, email link and documents carry over.
  - The first time, the app also copies your data from older versions it finds next to the new folder (e.g. in Downloads).

## For developers

- `modules/access.py` is Team access (invites, who can sign in).
- `core/web.py` contains the Agreements screens (employee list, Generate) and Settings.
- `modules/onboarding_invites.py`, `modules/pf_addition.py` and `modules/esign.py` are the Send Onboarding Form, PF Addition and Signatures tabs.
- `modules/join_form.py` is the built-in onboarding form; `modules/sign_page.py` the public signing page; `modules/send_doc.py` the ✉ Email feature; `core/mailer.py` sends every email.
- `modules/agreements/generator.py` fills the template and creates the PDF, using LibreOffice or MS Word.
- `tools/tag_template.py` and `tools/tag_offer_template.py` rebuild the templates if the approved wording changes.
- `modules/offer_letters.py` is the Offer Letters tab.
- Test: `python tests/test_app.py`
