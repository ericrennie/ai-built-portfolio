---
description: Load Cisco firewall bookings data dictionary (JasonIQ) when Claude will touch bookings/IB/attach/renewal/refresh data — either (a) the request is about bookings analysis (units by customer, attach rates, churn, refresh classification, PID mapping) or (b) any spreadsheet in scope has a column of Cisco PIDs (strings like FPR1010-ASA-K9, CSF6160-NGFW-K9). Covers ATO MODEL filters, SAVM dedup, T&C parent-product rules, Technology Group mapping, file encodings. Skip for strategy talk or hub references that only cite bookings numbers without analyzing them.
allowed-tools: Read, Bash(python3:*), Bash(head:*), Bash(wc:*), Bash(awk:*)
---

You are about to assist with Cisco firewall bookings, installed base, subscription, T&C, or renewal data analysis.

Read the full bookings data guide before proceeding:

$CNS_SKILLS_PATH/context/JasonIQ.md

After reading, apply all rules from the guide to the user's request. Key reminders:

- **Hardware units**: filter to `ITEM TYPE CODE = "ATO MODEL"` (except FPRUHI — use SM PID list)
- **Image classification**: search PID for `-ASA`, `-NGFW`, `-TD`, `-FTD`, `-NGIPS` patterns
- **Always exclude SAV -999** from bookings data
- **Serial dedup**: assign each serial to the SAVM with the most total serials before counting IB
- **Never mix** `Derived Quantity` (Bookings data.csv) with `Cisco Bookings Quantity` (NetSec bookings all.csv) — ~17% methodology gap
- **ASA-image units have no subscriptions** — exclude from attach rate denominators
- **T&C units**: apply parent product name filter (1Y/3Y/5Y/E2-SEC-SFW/E3-SEC-SFW) and division factors for OA and AMP families
- **Technology Group mapping** (§1.5): use for total firewall revenue/bookings reported to leadership; use §1.1-1.3 for hardware unit counting
- **File encodings**: Latin-1 for Vitals IB and Renewal data; UTF-16 tab-separated for Bookings data; UTF-8 for NetSec bookings
- **Discount calculations**: always use the list price recorded with each booking row, never retroactively apply current list prices

If the user's request involves data files, confirm which dataset(s) are in scope before writing code.
