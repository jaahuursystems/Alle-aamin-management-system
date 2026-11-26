# Alla Aamin Pharmacy — management system

Point of sale, stock and expiry management for **Alla Aamin Pharmacy**. Setup makes two staff, **Maamulaha** (owner) and **Farmashiiste** (pharmacist); rename them in the app (More → Users).
A phone app (PWA on GitHub Pages) that saves to a private Google Sheet through one Google Apps Script file.
Built from the same system as Saado / Yasmiinah POS, plus pharmacy features (below). The pharmacy's **name, logo and colours** can be changed in the app (Settings → Shop name & logo).

| Part | Where |
|---|---|
| App (what staff open) | `https://jaahuursystems.github.io/Alle-aamin-management-system/` |
| Database | Google Sheet **Alla Aamin Pharmacy** (private, in the owner's Drive) |
| Backend | `apps-script/Code.gs` — the only backend file, pasted into the Sheet's Apps Script |
| Script address | `config.js` → `API_URL` |
| This shop's details | `config.js` (`APP_KEY`, `BRAND`) and the **CLIENT** block at the top of `Code.gs` (Drive folder name, staff made by setup) |

## Files
| File | What it does |
|---|---|
| `index.html` | The page; loads the files below |
| `config.js` | The Apps Script `/exec` address. Kept alone so updates never overwrite it |
| `app.js` | Core: login, server calls, offline queue, scanner, PDF/CSV/Excel tools |
| `screens.js` | All screens (Sell, Shift, Customers, Reports, Products, Purchasing, Users, Settings…) |
| `i18n.js` | Somali text for every English text |
| `app.css` | Design system: native-app look, Inter font, colours from the theme the owner picks (default Teal & Mint) |
| `sw.js` | Offline support. **Raise `VERSION` on every release** |
| `guide.js` | Owner guide + one-page staff guide (Somali / English), shown in the app under More → Guide |
| `apps-script/Code.gs` | Whole backend: `setup()`, login, sales, shifts, reports, backups |
| `tests/` | Automatic tests (not used by phones) |

## First-time setup (owner)
1. Make a new Google Sheet named **Alla Aamin Pharmacy** → **Extensions → Apps Script**.
2. Delete everything in `Code.gs`, paste the whole of `apps-script/Code.gs`, press **Save** (💾).
3. In the function list at the top choose **setup**, press **Run**, and allow access (Advanced → Go to project → Allow).
4. **Deploy → New deployment →** ⚙️ **Web app**. *Execute as:* **Me**. *Who has access:* **Anyone**. **Deploy**. Copy the **Web app URL** (ends with `/exec`).
5. Put that URL in `config.js` on GitHub (`API_URL: '…/exec'`).

## Pharmacy features
* **Medicine details:** generic name, strength, form (tablet, syrup, injection…), shelf, and **Rx** (needs a prescription). Search finds generic names and shelves.
* **Batches & expiry:** each delivery is a batch with its own expiry date (product form → *New delivery*, a purchase order line, opening stock, or the import file). Tab **Batches** in the Sheet.
  The stock on the shelf is taken to be the latest-expiring batches (earliest expiry sold first), so sales, undo, refunds and stock counts need no batch work.
* **Expiry alerts:** Home and *Medicines → Expiring* list expired (red) and soon-expiring (amber, default 90 days — Settings) stock. Expired items are flagged on the sell screen.
* **Write-off:** expired / damaged batch → *Write off*; stock goes down by what is left of that batch and it is logged (StockLog type `expired`).
* **Prescription check:** a sale with an Rx medicine cannot be completed until staff tick *I have seen the prescription*; patient/doctor is saved in the sale note.
* **Selling by the tablet / strip:** switch on per medicine, tablets per box, price list (e.g. 1 tablet = 500, strip of 10 = 4,000).
* **Import:** `Medicines → Download template` (columns name, generic, strength, form, category, shelf, rx, barcode, price, cost, stock, lowStock, expiry, batch).

## Name, logo and colours
Owner → **Settings → Shop name & logo**: upload a logo (made small automatically), type the name, pick colours, **Save**. Every phone picks it up at its next login or refresh; emails use them too.
The home-screen icon of an already-installed app is the file `icons/icon-512.png` (change it there if needed).

## Purchasing
Purchase orders go **Draft → Sent to supplier → Received** (or Cancelled). Stock goes up only when an order is marked received.
Pay now, part now, or on credit; every payment is also an expense. Orders are shared as a PDF on WhatsApp. Supplier balance = goods received − payments.

## Updating the app later
* **App (screens, text):** edit the file on GitHub, then raise `VERSION` in `sw.js` (e.g. `aam-v1.0.1`), and the same number in `index.html`, `sw.js` and `app.js` (`node tests/version.test.js` checks). Phones get it the next time the app is opened.
* **Backend (`Code.gs`):** paste the new code into Apps Script, Save, then **Deploy → Manage deployments → ✏️ Edit → Version: New version → Deploy**.
  Never make a *new deployment* — that changes the address. If you ever do, paste the new address into `config.js`.
* New tabs/columns: run `setup()` again (safe to repeat).

## Backups
* Automatic: every night 03:00 (Hargeisa) a copy goes to Drive folder **Alla Aamin Pharmacy Backups** (last 30 days + 1st of each month for 24 months).
* By hand: in the app **Settings → Back up now**, or in the Sheet menu **Alla Aamin Pharmacy → Back up now**, or **File → Make a copy**.
* Restore: open the backup copy, open its Apps Script, deploy it, and put its address in `config.js` (or copy the tabs back into the main Sheet).

## Security
* Every action except the list of names needs a login token (6 hours). PINs are stored only as salted SHA-256 hashes.
* 5 wrong PINs lock an account for 5 minutes. Employees are limited to their business, their permissions and (unless allowed) their working hours.
* The server recalculates every price from the Sheet; prices sent by a phone are ignored. Every sale has a unique id, so retries never duplicate.
* No PINs, tokens or Sheet IDs are in this repository.
* Lost all owner PINs: in the Sheet menu **Alla Aamin Pharmacy → Reset an owner PIN**.

## Tests
`node tests/backend.test.js` and `node tests/backend-pharma.test.js` (backend rules), `python3 tests/pharma.py` with `POS_CLIENT=own node tests/server.js 8788` running (pharmacy screens), `sh tests/run-e2e.sh` (real browser, phone screen, sales, shift, refund, purchasing…) and `python3 tests/offline.py` with `node tests/server.js 8787` running (every tab offline, offline login, re-open offline).


