# Build Ledger — User Guide

Build Ledger tracks what your art and woodwork builds really cost: materials from your stock, wear on your tools, your time and other expenses. It also keeps your purchases, invoices and GST in one place.

Your data is encrypted on your device with your password before it is saved or sent anywhere. Nobody can read it without your password, not even the server.

---

## Contents

1. Getting started
2. Signing in
3. Projects
4. Stock
5. Scanning a receipt into stock
6. Tools
7. Books: vendors, purchases, customers, invoices
8. Photos and documents
9. Reports
10. More: settings, sync, security and backups
11. Using more than one device
12. If something goes wrong
13. Quick answers

---

## 1. Getting started

Open the address your administrator gave you, for example `https://build-ledger.yourdomain.com`. On a phone, add it to your home screen: in the browser menu choose **Add to Home screen**.

### Create your account

1. Enter a **Username** (letters and numbers; dots, dashes, underscores and @ are allowed).
2. Enter a **Password** of at least 10 characters, and type it again to confirm.
3. To use the app on more than one device, leave **Sync my data between devices through a server** ticked and check the **Server URL**. It is normally filled in for you. *This is the only time you enter it.*
4. Tap **Create account**.

### Save your recovery key

Next, the app shows a **recovery key**. It is the only way to reset a forgotten password.

- Tap **Copy**, **Download** or **Email it to me**, and keep it somewhere safe, such as a password manager.
- Type the **last 4 characters** to confirm you have it, then tap **Continue**.

> If you lose both your password and your recovery key, your data cannot be recovered by anyone. Keep sync on, or export a backup regularly.

---

## 2. Signing in

You only need your **username** and **password**.

Under the password box, a note tells you whether **server sync is on** and which server it uses. You don't need to enter the server again. To change it, go to **More → Server sync** after signing in.

- After 5 wrong passwords the app makes you wait before trying again, and the wait gets longer each time.
- The app locks itself when you haven't used it for a while (5 minutes by default; change it in **More → Security**).
- If you turned on **multi-factor authentication (MFA)**, the app then asks you to verify it's you: tap **Use passkey or security key**, enter the 6-digit code from one of your authenticator apps, or use a recovery code. If you chose **2 different extra methods**, you do this twice with two different methods (for example your passkey, then a code).

---

## 3. Projects

The **Projects** tab lists your builds with their status, tags and total cost.

### Create a project

Tap **New project** and enter:

| Field | What it is for |
|---|---|
| Name | For example "Walnut coffee table" |
| Tags | Words separated by commas, e.g. `walnut, table` |
| Reference | Client, link or sketch number |
| Description | Notes |
| Profit margin on cost (%) | Used to suggest a selling price |
| Status | Building, Finished or Sold |

### Add costs to a project

Open the project. The buttons under the total do the following:

- **Use stock**: takes material from your stock (see below).
- **Use tool**: charges wear on a tool, e.g. 2 hours of router use. Accessories linked to the tool, such as router bits, are charged automatically.
- **Add cost**: labour, travel, vehicle, materials not kept in stock, or anything else (quantity × rate).
- **Invoice**: creates a customer invoice for the project (see section 7).

The project page shows the **total build cost**, the **suggested price** at your margin, the **profit**, and a breakdown by type of cost.

### Use stock on a project

1. Tap **Use stock**.
2. **Search stock**: type part of the name. Upper and lower case don't matter, and every word you type must appear in the name. For example, `screw` lists every kind of screw you have ("Bugle Head Screw 8g", "wood screws 4x40", "Screw cups brass"), and `screw 8g` narrows it down. Tap the item you want. Use **Change** to pick a different one.
3. **Stock lot**: leave **Oldest lot first** (the oldest stock is used first, at the price you paid for it), or pick a specific batch.
4. **Quantity used**: the app shows the **calculated cost**, e.g. "1 pcs at $1.00 each".
5. **Charge to this project (total)**: this is filled in with the calculated cost. Change it when this project should carry more of the cost.
6. Tap **Add to project**.

**Example: a set used for one project.** You bought a set of 4 hinges for $4, so each hinge is $1. This project uses 1 hinge, but the other 3 won't suit anything else you make. Enter **4** in **Charge to this project**. The project is charged $4, and your stock still shows **3 hinges at $1.00 each**. If you later use them on other projects, those projects are charged $1 each.

A stock line charged this way shows "charged (calculated $1.00)" in the project's cost list.

### Change or remove a cost

- Next to a stock line, tap **Edit** to change the **quantity used**, the **stock lot**, the **date** or the **charge to this project**. More quantity takes more from stock; less puts the difference back. **Use the calculated cost** sets the charge back to the normal unit-cost amount.
- Tap **Delete** to remove a cost. Stock used by that line goes back into stock, and tool hours are given back.

**Delete project** removes the project and its costs, and returns any stock it used.

---

## 4. Stock

The **Stock** tab lists every material with the quantity on hand. Items below their low-stock level are highlighted. Use the **Search stock** box at the top to find items: it works the same way as in Use stock (any case, every word must match).

### Add stock by hand

Tap **New item** and enter the name, unit (pcs, m, L, ml, kg…), an optional low-stock alert level, the quantity and the **total price paid**. The app works out the unit cost.

If an item with the same name and unit already exists, you can **add it as a new batch** of that item or keep it separate.

### Batches (lots)

Each purchase of an item is kept as its own batch (lot), with its own date and price. When you use stock on a project, the oldest batch is used first, so project costs match what you really paid.

### View and edit a stock item

Tap an item on the Stock tab. You see what is on hand, its value, every lot, and the projects it was used in.

- **Edit item**: change the **name**, **unit** or **low stock alert** level. Renaming also updates the name on the item's purchase lines.
- **Add stock (new lot)**: enter the date, quantity bought and total paid (before GST).
- **Edit lot**: correct a lot's **date**, **quantity bought**, **total paid (before GST)** or **on hand now**.
  - Changing the total changes the unit cost. Project lines that used this lot are updated to the new cost, except lines where you set the charge yourself.
  - If the lot came from a purchase, that purchase line is updated as well (GST is worked out again).
  - The quantity bought can't be less than what projects have already used from the lot.
  - **On hand now** is for a stocktake, for example after breakage or loss.
- **Remove lot**: only for a lot that hasn't been used. If it came from a purchase, its purchase line is removed too.
- **Delete item**: only for an item that has never been purchased or used.

### Merge two items

If the same material was entered twice under different names, tap **Merge**. Choose the item to keep and the one to merge into it. All batches, project uses and purchase lines move to the kept item.

> The best way to add stock is through a **purchase** (section 7) or a **scanned receipt** (section 5). That way the vendor, invoice number and GST are recorded as well.

---

## 5. Scanning a receipt into stock

Save typing: let the app read your receipt, docket or invoice and turn each line into stock.

1. Go to **Stock → Scan receipt**. You can also start from **Books → Purchases → Scan receipt**, or from **New purchase → Scan a receipt instead**.
2. Tap **Take photo** (or **Choose image** for a photo you already have).
   - Lay the receipt flat in good light and fit the whole receipt in the frame. A slight tilt is fine.
   - The first scan takes a little longer while the text reader loads.
3. **Check the scanned receipt.** Every item line on the receipt becomes its own numbered card. The app understands common layouts:
   - shop receipts with the price at the end of the line
   - tax invoices with **Qty, Description, Unit price, Amount** columns
   - hardware dockets with item codes, **Qty, Price, Total** columns
   - quantity lines such as "2 @ $3.50" or "0.452 kg @ $12.99/kg", and barcode lines under the description
   - discount lines (taken off the line above)

   At the top you also get the **Vendor** (matched to an existing vendor, or a new one with the name, ABN, phone and address from the receipt), the **Receipt / invoice no.**, the **Date** and the **GST** setting (prices include GST, GST added on top, or no GST).
4. **Edit before adding.** Nothing is saved until you tap Add to inventory. On each line you can change:
   - **Description**
   - **Stock item**: an existing item, or **+ New stock item**. The app picks a matching item where it can.
   - **Quantity**, **Unit** and **Line total**. Under each line the app shows the unit cost, e.g. "$12.50 each · $11.37 each before GST (stock cost)".
   - Untick **Add this line** for anything you don't want in stock (delivery, bags), or tap **Remove**.
   - **Add a line** for anything that was missed.
   - **Other lines on the receipt** lists text that had no price or wasn't recognised. Tap **Add as item** to move one into the list and fill in its quantity and total.
   - **Scan another page** adds the lines from a second photo, for long dockets or multi-page invoices.
5. Check the summary: **Lines ticked** should equal the **Receipt total**. A warning appears if they don't match.
6. Choose one of:
   - **Add to inventory**: creates the purchase and adds every ticked line to stock at its price without GST. Keep **Keep the receipt photo with the purchase** ticked to store the photo(s) with it.
   - **Enter manually**: opens the normal purchase form instead.
   - **Cancel**: nothing is saved.

Tap **Show the scanned text** to see exactly what was read. Anything added can still be corrected later in **Stock** (Edit item / Edit lot).

> Scanning happens on your device. The photo is not sent to any online service.

---

## 6. Tools

The **Tools** tab charges a fair share of each tool's price to the projects that use it.

1. Tap **New tool**. Enter the name and **purchase price**.
2. Enter the **expected lifetime** and its **unit** (hours, uses, metres…). Common tools suggest a lifetime; tap **Use estimate** to accept it.
3. For an accessory (e.g. a router bit), choose its **parent tool** and how much is used per unit of the parent. It is then charged automatically whenever the parent tool is used.

The cost per unit is price ÷ lifetime. The bar shows how much of the lifetime is used up, and turns orange once you pass it (time to budget for a replacement).

---

## 7. Books: vendors, purchases, customers, invoices

The **Books** tab has four sections: **Vendors**, **Purchases**, **Customers** and **Invoices**.

### Vendors and customers

Tap **New vendor** or **New customer**. Only the name is required. You can also add phone, email, website, address, ABN, payment terms, an alternate contact and notes.

**Scan details from a photo** fills these in from a business card, letterhead or invoice.

### Purchases (bills from suppliers)

1. **New purchase**: choose the vendor, enter their invoice number and date, and choose how GST is shown (included, added on top, or none).
2. **Add material**: each material line creates a stock batch at the cost **without GST**.
3. **Add charge**: freight, delivery and similar. These count toward the bill total and GST but not toward stock cost.

Deleting a purchase removes the stock batches it created.

### Invoices (bills to customers)

From a project, tap **Invoice**:

1. Choose the customer, or **+ New customer** and enter their details right there.
2. Enter the price (the suggested price is filled in), and choose how GST is shown and the rate.
3. Add a note if you like and save. The project is marked **Sold**.

Invoices are numbered automatically, e.g. `ART-20261124-001`. Change the prefix in **More**.

Open an invoice to **Print or save as PDF**, or **Mark as paid** / unpaid. Your business name and details from **More** appear on the invoice.

---

## 8. Photos and documents

Projects, purchases, invoices, vendors and customers have an **Attach file** button for photos and PDFs, such as progress photos, receipts and quotes.

- Large photos are made smaller automatically to save space.
- Files are encrypted and stored **on the device where you added them**. They are **not synced** to your other devices, so open them on the device you added them from.
- Tap a file to view or download it.

---

## 9. Reports

The **Reports** tab offers:

| Report | Shows |
|---|---|
| Sales and invoices | Every invoice with GST, cost and profit |
| GST summary | GST collected on sales vs GST paid on purchases, and the net amount payable or refundable |
| Customer summary / Customer details | Sales per customer; contact list |
| Purchases from vendors / Vendor details | Spending per vendor; contact list |
| Project profit | Cost, price and profit per project |
| Balance stock by lot / by item | What is in stock and what it is worth |

Use the **From** and **To** dates and the customer, vendor or status filters. **Export CSV** opens in Excel or Google Sheets. **Print** prints the report or saves it as a PDF.

---

## 10. More: settings, sync, security and backups

### Settings

Business name, business details for invoices (address, ABN, phone), invoice number prefix, default GST rate and currency symbol. Tap **Save settings**.

### Server sync

Shows the status, username, last sync time and server address.

- **Sync now**: syncs immediately. You normally don't need this, because sync runs on its own after changes, every 30 seconds while the app is open, and when you come back to the app.
- **Change server**: when your administrator gives you a new server address. Choose what happens to your data:
  - **Move my data to the new server (recommended)**: the latest data is moved, and your other devices switch to the new server by themselves.
  - **Use this device's data on the new server, delete the old server copy**: your other devices stop syncing but keep their own data.
  - **Use this device's data on the new server, keep the old server copy**: your other devices carry on with the old server.
- **Turn off sync**: choose to **keep** the copy on the server (your other devices can carry on) or **delete** it (your other devices stop syncing and keep their own data). The data on this device is always kept.
- **Turn on sync**: enter your username, the server address and your password.

### Security

- **Change password**, **New recovery key**, **Lock now** and **Lock automatically after** 1, 5, 15 or 30 minutes (see below).

### Multi-factor authentication (MFA)

MFA means signing in needs your password **plus** something only you have. It replaces the earlier "two-factor" option. If you had two-factor turned on, it is now your first MFA method: the same authenticator app and the same recovery codes keep working.

You can add as many methods as you like:

- **Authenticator app**: tap **Add authenticator app**, scan the QR code with Google Authenticator, Microsoft Authenticator, Aegis, 1Password or similar, give it a name and enter the 6-digit code. You can add one per phone or tablet.
- **Passkey or security key**: tap **Add passkey or security key**, give it a name ("My phone", "YubiKey") and confirm with your fingerprint, face, PIN or by touching the key. A passkey works only at the address where you added it, so also keep an authenticator app as a backup.
- **Recovery codes**: when you add your first method you get 8 single-use codes. Save them somewhere safe. **New recovery codes** replaces them.

**Signing in needs**: choose **Password + 1 extra method** (the usual) or **Password + 2 different extra methods** (stronger; for example passkey and code). A recovery code on its own always gets you in, for when you have lost your devices.

To **remove** a method, go back to 1 extra method, or make new recovery codes, you first confirm it's you with one of your current methods. Removing the last method turns MFA off.

### Password and recovery key

- **Change password**: with sync on, your other devices will ask for the new password once.
- **New recovery key**: makes a new key; the old one stops working.
- **Lock now** and **Lock automatically after** 1, 5, 15 or 30 minutes.

### Backups

- **Export everything (encrypted)**: one password-protected file (`.blx`) with all data, documents, reports and spreadsheets. This is the backup to keep.
- **Plain zip (not encrypted)**: the same content anyone can open. Store it carefully.
- **Import backup**: restores a `.blx`, `.zip` or `.json` backup. It **replaces** the data currently on this device (you are asked to confirm). With sync on, the restored data is then synced to your other devices.

### Erase this device

Removes all data from this browser only. Export a backup first. Your server copy is not touched.

### Help

**User guide** (this guide) and **Administrator guide**.

---

## 11. Using more than one device

1. On the new phone, tablet or computer, open the app address.
2. Choose **Create account** and enter the **same username, password and server URL** as on your first device.
3. Your data is restored from the server. You don't get a new recovery key: keep using the one from your first device.

From then on, changes on any device appear on the others within about 30 seconds while the app is open. If two devices change different things, both changes are kept. If they change the same thing, the most recent change wins.

**Already have data on a second device that was used without sync?** Go to **More → Turn on sync** on that device. If its password is different from your account password, the app asks for the account password and merges the data. After that, the device uses the account password.

---

## 12. If something goes wrong

| Problem | What to do |
|---|---|
| Lost your phone with the authenticator app or passkey | Sign in with your password and a **recovery code**. Then in **More → Multi-factor authentication**, remove the lost method and add a new one. |
| Forgot your password | On the sign-in screen tap **Forgot password?**, enter your recovery key and choose a new password. MFA is turned off; add your methods again in **More → Multi-factor authentication**. |
| Lost your password **and** recovery key | Tap **Forgot password? → Erase this device**, then **Create account** with your sync username and the password from another device. Your data comes back from the server. Without sync, import your latest backup. |
| "Wrong username or password" | Check the username in the box, and Caps Lock. After a password change on another device, use the new password. |
| Status says **Offline** | Your changes are kept and sent automatically when the connection is back. |
| "The server did not accept your sign-in" | The password was changed on another device. Enter the current password when asked. |
| A notice says sync was moved or turned off | Another of your devices moved or deleted the server copy. Your data on this device is safe. Read the notice in **More → Server sync**. |
| Scanning reads lines wrongly | Retake the photo flat, in good light, with the whole receipt in view. Correct the lines on the review screen, add missed ones from **Other lines on the receipt** or with **Add a line**, or tap **Enter manually**. After adding, fix any item in **Stock → Edit item / Edit lot**. |
| Entered a stock item or price wrongly | Tap the item on the **Stock** tab and use **Edit item** or **Edit lot**. There's no need to delete and re-add it. |
| "Encryption needs a secure connection" | Open the app through its https address, not plain http. |
| A photo says "not on this device" | It was added on another device. Open it there. |

---

## 13. Quick answers

**What is the difference between 2FA and MFA?** Two-factor (2FA) allowed one authenticator app. MFA lets you add several: authenticator apps, passkeys and security keys, and choose whether signing in needs one or two of them. Your old setup carries over automatically.

**Is my data private?** Yes. It is encrypted on your device before it is stored or synced. The server only stores scrambled data and cannot read it.

**Does sign-in need the server address?** No. You enter it once when you create your account (or turn sync on). After that, just your username and password.

**Can I use the app offline?** Yes, once it is open. Changes sync when you are back online.

**Why is the GST on a purchase not in my stock cost?** You claim GST back, so stock and project costs use prices without GST. The GST is shown in the GST summary report.

**I used one item from a pack, but the rest is no good for other builds. Can the project carry the whole pack?** Yes. In **Use stock**, or with **Edit** on the project line, enter the full pack price in **Charge to this project**. The rest stays in stock at its normal unit price.

**How do I find an item quickly when I have lots of stock?** Type part of its name in **Search stock**, e.g. `screw`.

**How do I move everything to a new phone?** Sign up on the new phone with the same username, password and server URL. Without sync: export an encrypted backup on the old phone and import it on the new one.
