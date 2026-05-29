# User Manual — Cable Connection Management System

Welcome! This guide walks you through everyday use of the **Cable Connection Management System** (in-app brand: **Royal Cable Connection Center**). It is written for operators and front-desk staff — no technical background required.

By the end of this manual you will know how to sign in, read the dashboard, and manage customers, maintenance records, and suggestions.

Throughout this guide we use the built-in demo account as our example:

> **Demo login:** username `admin` · password `Password123`

---

## Table of contents

1. [What this app does](#1-what-this-app-does)
2. [Getting started: signing up, in, and out](#2-getting-started-signing-up-in-and-out)
3. [The dashboard: KPI cards and charts](#3-the-dashboard-kpi-cards-and-charts)
4. [Managing customers](#4-managing-customers)
5. [Managing maintenance records](#5-managing-maintenance-records)
6. [Collecting suggestions](#6-collecting-suggestions)
7. [Light and dark mode](#7-light-and-dark-mode)
8. [Using the app on your phone](#8-using-the-app-on-your-phone)
9. [Deleting your account](#9-deleting-your-account)
10. [Quick reference](#10-quick-reference)

---

## 1. What this app does

The Cable Connection Management System is a simple web app for running a cable-connection business. From one place you can:

- Keep a **customer directory** (who they are, when they joined, where they live, how to reach them).
- Track **maintenance records** with fees and a quality rating.
- Collect **suggestions** and feedback from people you serve.
- See the health of your business at a glance on a visual **dashboard** with charts and key numbers.

Everything runs in your web browser. There is nothing to install on your computer — just open the address your administrator gave you (during local testing this is usually `http://127.0.0.1:8000`).

---

## 2. Getting started: signing up, in, and out

### Signing up (creating an account)

1. Open the app in your browser.
2. On the welcome page, choose **Sign up** (or **Register**).
3. Pick a **username** — this is the name you will log in with.
4. Choose a **password** and type it in.
5. Select **Create account**.

You will be signed in automatically and taken to your dashboard.

> **Note:** You log in with your **username**, not just a password. Your password is stored securely (it is scrambled with industry-standard protection and can never be read back), so keep it somewhere safe — staff cannot look it up for you.

### Signing in

1. Open the app and choose **Sign in** (or **Log in**).
2. Enter your **username** — for the demo, type `admin`.
3. Enter your **password** — for the demo, type `Password123`.
4. Select **Sign in**.

You land on the dashboard. If the username or password is wrong, you will see a friendly message — just try again.

### Signing out

1. Find your account menu or the **Sign out** button (usually in the top corner of the page).
2. Select **Sign out**.

You are returned to the welcome page, and your session is closed. Always sign out on shared or public computers.

---

## 3. The dashboard: KPI cards and charts

After you sign in, the **dashboard** is your home base. It gives you a quick, visual summary of your business.

![Dashboard (light mode)](screenshots/dashboard-light.png)

### KPI cards (the key numbers)

At the top you will see a row of **KPI cards** — "KPI" just means *key performance indicator*, the headline numbers that matter most. Each card shows one big figure, such as:

- **Total customers** — how many customers are in your directory.
- **Maintenance records** — how many maintenance entries you have logged.
- **Suggestions** — how many pieces of feedback you have collected.

Read each card as "this is the current total." When you add or delete records, the numbers update.

### Charts

Below the cards you will find two bar charts that turn your data into pictures:

1. **Customers by joining year** — a bar for each year, showing how many customers joined in that year. Taller bars mean more new customers that year. This helps you spot growth or quiet periods.
2. **Rating distribution** — shows how your maintenance ratings (0 to 10) are spread out. Lots of high bars on the right means happy, well-rated service; bars on the left flag areas to improve.

### Recent activity

The dashboard also shows a short **recent activity** list so you can see the latest additions at a glance.

> **If the dashboard looks empty:** that is normal for a brand-new account. The charts and lists fill in as soon as you start adding customers, maintenance records, and suggestions. You may also see friendly "nothing here yet" messages until then.

![Dashboard (dark mode)](screenshots/dashboard-dark.png)

---

## 4. Managing customers

The **Customers** section is your address book of cable subscribers. Open it from the main navigation.

### What each field means

When you add a customer, you will fill in these fields:

| Field | What to enter |
| --- | --- |
| **Code** | A short unique ID for the customer (for example, `C001`). No two customers can share the same code. |
| **Name** | The customer's full name. |
| **Phone** | A contact phone number. |
| **Joining year** | The year the customer joined (for example, `2024`). This feeds the "Customers by joining year" chart. |
| **Address** | Where the customer lives or where the connection is installed. |

### Adding a customer

1. Go to the **Customers** page.
2. Fill in the form: **Code**, **Name**, **Phone**, **Joining year**, and **Address**.
3. Select **Add customer** (or **Save**).
4. The new customer appears in the list and a small confirmation message pops up.

> **Tip:** If you reuse a code that already exists, the app will let you know so you can pick a different one.

### Searching for a customer

1. Find the **search box** at the top of the Customers list.
2. Start typing a name, code, or other detail.
3. The list filters as you type — no need to press a button. Matching customers appear instantly.

To see everyone again, simply clear the search box.

### Deleting a customer

1. Find the customer in the list (search if needed).
2. Select the **Delete** button on that row.
3. Confirm if you are asked to.

The customer is removed from the directory and the dashboard totals update.

> **Heads up:** Deleting is permanent. Make sure you have the right customer before confirming.

---

## 5. Managing maintenance records

The **Maintenance** section tracks service and maintenance jobs, what they cost, and how well they went. Open it from the main navigation.

### What each field means

| Field | What to enter |
| --- | --- |
| **Code** | A short unique ID for the maintenance record (for example, `M001`). No two records can share the same code. |
| **Name** | A label for the job or the person/connection it relates to. |
| **Fees** | The amount charged for the maintenance. |
| **Rating** | A quality score from **0 to 10** (0 = poor, 10 = excellent). This feeds the "Rating distribution" chart. |

### Adding a maintenance record

1. Go to the **Maintenance** page.
2. Fill in **Code**, **Name**, **Fees**, and **Rating** (0–10).
3. Select **Add record** (or **Save**).
4. The record appears in the list with a confirmation message.

### Searching maintenance records

1. Use the **search box** at the top of the list.
2. Type any part of a name or code.
3. The list filters live as you type. Clear the box to see all records again.

### Deleting a maintenance record

1. Locate the record (search if needed).
2. Select **Delete** on that row.
3. Confirm if prompted.

The record is removed and the rating chart updates.

---

## 6. Collecting suggestions

The **Suggestions** section is where you record feedback, ideas, and complaints from the people you serve. Open it from the main navigation.

### What each field means

| Field | What to enter |
| --- | --- |
| **Code** | A short unique ID for the suggestion (for example, `S001`). No two suggestions can share the same code. |
| **Name** | The name of the person giving the feedback. |
| **Message** | The suggestion or comment itself. |

### Adding a suggestion

1. Go to the **Suggestions** page.
2. Fill in **Code**, **Name**, and **Message**.
3. Select **Add suggestion** (or **Save**).
4. It appears in the list with a confirmation message.

### Searching suggestions

1. Use the **search box** at the top of the list.
2. Type any part of a name, code, or message.
3. Results filter as you type. Clear the box to see everything again.

### Deleting a suggestion

1. Find the suggestion (search if needed).
2. Select **Delete** on that row.
3. Confirm if prompted.

The suggestion is removed from the list.

---

## 7. Light and dark mode

The app comes in two looks: a bright **light mode** and an easy-on-the-eyes **dark mode**.

1. Look for the **sun / moon button** in the top bar.
2. Select it to switch:
   - **Sun** showing → you are in dark mode; select it to go light.
   - **Moon** showing → you are in light mode; select it to go dark.

Your choice is remembered, so the app opens the way you like it next time. Use dark mode in low light to reduce eye strain.

---

## 8. Using the app on your phone

The app is **responsive**, meaning it automatically reshapes itself to fit phones, tablets, and desktops.

On a smaller screen you will notice:

- KPI cards stack into a single column so they are easy to read.
- Menus may collapse into a compact menu button — tap it to see the navigation links.
- Forms and lists scale to the width of your screen; scroll up and down as normal.
- The sun/moon button and search boxes work exactly the same as on a computer.

Everything you can do on a desktop — adding, searching, and deleting records — works the same way with taps instead of clicks. No separate app to download; just open the same web address in your phone's browser.

---

## 9. Deleting your account

If you no longer need your account, you can remove it.

1. Make sure you are **signed in**.
2. Open your **account settings** or profile area.
3. Choose **Delete account**.
4. Confirm when asked.

> **Important:** Deleting your account is permanent and signs you out. Be sure before you confirm. If you only want to step away for now, use **Sign out** instead (see [section 2](#2-getting-started-signing-up-in-and-out)).

---

## 10. Quick reference

| I want to... | Where to go | What to do |
| --- | --- | --- |
| Sign in | Welcome page → Sign in | Enter username and password (demo: `admin` / `Password123`) |
| See key numbers and charts | Dashboard | Read the KPI cards and the two bar charts |
| Add a customer | Customers | Fill code, name, phone, joining year, address → Save |
| Find a customer | Customers → search box | Type to filter the list live |
| Add a maintenance record | Maintenance | Fill code, name, fees, rating (0–10) → Save |
| Collect feedback | Suggestions | Fill code, name, message → Save |
| Switch the theme | Top bar | Select the sun / moon button |
| Sign out | Top corner | Select Sign out |
| Delete my account | Account settings | Select Delete account and confirm |

---

## Need help?

If something does not look right, try refreshing the page or signing out and back in. For further assistance, reach the project author:

- **Email:** aashish@marketdoctorsonline.com
- **GitHub:** https://github.com/aashishbharti04
- **LinkedIn:** https://in.linkedin.com/in/aashana1012
- **YouTube:** https://www.youtube.com/@CodeWithAsur
- **Instagram:** https://www.instagram.com/asurwave1012

---

*Cable Connection Management System v1.0.0 — © 2026 Aashish Bharti. Released under the MIT License.*
