# Cisco Firewall Product Bookings Data Guide

**Purpose:** General-purpose data dictionary for any analysis involving Cisco firewall hardware bookings, installed base, software subscriptions, Term & Content (T&C) reporting, and renewal data. Not tied to a specific analysis — intended as a reference for humans or AI agents working with these datasets.

**Last updated:** 2026-04-20

---

## 1. Hardware Unit Counting Rules

### 1.1 Product Families

Only rows belonging to these product families represent firewall hardware:

| Family | Platforms | Notes |
|---|---|---|
| ASALOW | ASA5505, ASA5506 | End of sale, past LDOS |
| ASAMID | ASA5508, ASA5510, ASA5512, ASA5515, ASA5516, ASA5518, ASA5520, ASA5525, ASA5540, ASA5545, ASA5550, ASA5555 | End of sale; spans Low/Mid and Mid performance tiers |
| ASAHIGH | ASA5580, ASA5585 | Legacy high-end ASA |
| FPMID | 7010, 7020, 7030, 7050, 7110, 7115, 7120, 7125 | Legacy Firepower 7000 series |
| FPHIGH | 8120, 8130, 8140, 8250, 8260, 8270, 8350, 8360, 8370, 8390 | Legacy Firepower 8000 series |
| FPRLOW | FPR1010, FPR1120, FPR1140, FPR1150 | New-gen (1000 series) |
| FPRMID | FPR2110, FPR2120, FPR2130, FPR2140 | Firepower 2100 series |
| FPRMID3 | FPR3105, FPR3110, FPR3120, FPR3130, FPR3140 | New-gen (3100 series) |
| FPRHIGH | FPR4110, FPR4112, FPR4115, FPR4120, FPR4125, FPR4140, FPR4145, FPR4150 | Legacy Firepower 4100 series |
| CSF200 | CSF220, CSF240, CSF260 | Cisco Secure Firewall, ultra low end |
| CSF1200 | CSF1210, CSF1220, CSF1230, CSF1240, CSF1250, CSF1260 | New-gen |
| CSF4200 | CSF4215, CSF4225, CSF4245 | New-gen |
| CSF6100 | CSF6120, CSF6130, CSF6160, CSF6170 | New-gen, ultra-high tier |
| FPRUHI | FPR9K-SM-24/36/40/44/48/56 | Security modules (special counting rules) |
| CSF2300 | CSF2320, CSF2330, CSF2340 | **Planned (Holborn, ~late CY27)** — replaces FPR3100 Low (3105/10/20) |
| CSF3300 | CSF3360, CSF3380 | **Planned (Holborn, ~late CY27)** — replaces FPR3100 High (3130/40) |
| CSF4300 | CSF4310, CSF4320, CSF4340 | **Planned (Holborn, ~mid CY28)** — replaces CSF4200 series |

### 1.2 Item Type Filter

**Rule:** Only count rows where `ITEM TYPE CODE = "ATO MODEL"`.

**Exception — FPRUHI (FPR9K Security Modules):** Ignore the ATO MODEL filter entirely. Instead, only count rows where the Product ID exactly matches one of these SM module PIDs:

```
FPR9K-SM-24, FPR9K-SM-24-RF, FPR9K-SM-24=
FPR9K-SM-36, FPR9K-SM-36-RF, FPR9K-SM-36=
FPR9K-SM-40, FPR9K-SM-40=
FPR9K-SM-44, FPR9K-SM-44-RF, FPR9K-SM-44=
FPR9K-SM-48, FPR9K-SM-48=
FPR9K-SM-56, FPR9K-SM-56=
```

**Why:** The FPR9K chassis (FPR-9300, FPR-9300=) is a shared enclosure — the security module (SM) is the compute unit that determines firewall capacity. Counting chassis instead of modules would undercount. The `-RF` suffix indicates refurbished; `=` indicates an equivalent/replacement SKU.

### 1.3 Firewall Image Classification (ASA / FTD / FPS)

After applying family and item type filters, classify each PID by searching the Product ID string:

| Classification | Pattern in Product ID | Meaning |
|---|---|---|
| **ASA** | Contains `-ASA` | Running ASA image (traditional firewall) |
| **FTD** | Contains `-NGFW`, `-TD`, `-FTD`, or `-NGIPS` | Running Firepower Threat Defense image (next-gen firewall) |
| **FPS** | Contains `FPWR` or `-IPS` | Running legacy Firepower Services image |

**Fallback rules:**
- ASALOW / ASAMID / ASAHIGH PIDs that don't match any pattern above → classify as **ASA**
- ASAHIGH PIDs containing `S10F`, `S20F`, `S40F`, or `S60F` → classify as **FPS** (these are Firepower Services modules for ASA5585)
- FPRUHI (FPR9K-SM-*) → cannot be classified as ASA/FTD/FPS from the PID alone. Report as **"ASA/FTD (FPR9K)"**
- All other unclassified PIDs → classify as **FPS**

### 1.4 Exclusions

- PIDs containing `STACK` in Product ID or Product Name → exclude (stacking kits, not firewall units)
- `ASA5585-PWR-AC-RF` → exclude (power supply, not a firewall)

### 1.5 Technology Group Classification (Broader Scope)

The product family and PID-regex approach in §1.1–1.3 covers hardware unit counting and image classification. For analyses that need to scope **all firewall bookings** (hardware + subscriptions + management + virtual + ELAs), use the authoritative `Technology Group - PF - PID mapping.csv` file instead.

**How it works:** The mapping file assigns each PID and Product Family to a Technology Group (Firewall, ISE, Secure Workload, Hypershield, Isovalent). Classify rows by PID match first, then Product Family fallback:

```python
m = pd.read_csv('Technology Group - PF - PID mapping.csv', encoding='utf-16', sep='\t')
m.columns = m.columns.str.strip()
pid_map = m.set_index('Product Name')['Technology Grouping'].to_dict()
pf_map = m.groupby('Product Family')['Technology Grouping'].agg(
    lambda x: x.mode().iloc[0]).to_dict()

df['Technology Group'] = df['Product ID'].map(pid_map).fillna(
    df['Product Family'].map(pf_map))
fw = df[df['Technology Group'] == 'Firewall']
```

**Coverage:** PID match covers ~96% of rows; PF fallback covers virtually all remaining.

**What Technology Group = Firewall includes beyond §1.1:** Virtual firewalls (ASAv, FTDv), Radware, GWNG, ISA-3000, Security ELAs, management (FMC/CDO/CSM), and all T&C subscriptions.

**When to use which:**
- **§1.1–1.3** (product family + PID regex): hardware unit counting, image classification (ASA/FTD/FPS), platform-level analysis
- **§1.5** (Technology Group): total firewall revenue, bookings trends, any analysis reported to leadership

---

## 2. PID Anatomy & Base Model Extraction

### 2.1 PID Naming Convention

Full PIDs follow the pattern: `{platform}{variant}-{image}-K9`

Examples:
- `FPR2140-ASA-K9` → platform FPR2140, ASA image
- `CSF1230-TD-K9` → platform CSF1230, Threat Defense image
- `ASA5506-K9` → platform ASA5506 (no image suffix — ASA by default)

### 2.2 Suffix Reference

| Suffix | Meaning |
|---|---|
| `-ASA-K9` | ASA image |
| `-NGFW-K9` | Next-Gen Firewall (FTD) image |
| `-TD-K9` | Threat Defense (FTD) image |
| `-FTD-K9` | Firepower Threat Defense image |
| `-NGIPS-K9` | Next-Gen IPS image |
| `-BUN-K9` | Bundle (typically FTD + licenses) |
| `-SP-K9` | Security Plus license variant |
| `-AMP-K9` | Advanced Malware Protection appliance |
| `-K9` / `-K8` | Crypto-capable / non-crypto (base ASA models) |
| `-K9=` | Equivalent/replacement SKU |
| `-RF` | Refurbished unit |

### 2.3 Base Model Extraction Rules

To normalize a full PID to its base model (for mapping, grouping, and join operations):

1. Strip image and crypto suffixes: remove `-ASA-K9`, `-NGFW-K9`, `-TD-K9`, `-FTD-K9`, `-BUN-K9`, `-SP-K9`, `-NGIPS-K9`, `-AMP-K9`, `-K9`, `-K8`, `-K9=`
2. Strip refurbished suffix: remove `-RF`
3. Apply variant normalizations:

| Pattern | Normalized To | Example |
|---|---|---|
| `CSF1220CX` | `CSF1220` | Desktop variant |
| `CSF1210CP` | `CSF1210CE` | PoE variant → CE base |
| `CSF6160-A` | `CSF6160` | Sub-variant |
| `ASA5506H` | `ASA5506` | Ruggedized variant |
| `ASA5516-FPWR` | `ASA5516` | Firepower Services bundle |
| `FPR-4110` | `FPR4110` | Hyphenated variant |
| `FPR1010E` | `FPR1010` | E-variant |

**Implementation note:** Apply these in order — strip the image/crypto suffix first, then normalize variants. The regex-based approach is defined in `extract_base_model()` in both `refresh_analysis.py` and `build_dashboard.py`.

---

## 3. Platform Taxonomy

### 3.1 Generation Classification

| Classification | Platforms |
|---|---|
| **Legacy** | ASA5505, ASA5506, ASA5508, ASA5510, ASA5512, ASA5515, ASA5516, ASA5518, ASA5520, ASA5525, ASA5540, ASA5545, ASA5550, ASA5555, ASA5580, ASA5585 |
| **Legacy** | FPR2110, FPR2120, FPR2130, FPR2140 |
| **Legacy** | FPR4110, FPR4112, FPR4115, FPR4120, FPR4125, FPR4140, FPR4145, FPR4150 |
| **Legacy** | FPR9K-SM-24, FPR9K-SM-36, FPR9K-SM-40, FPR9K-SM-44, FPR9K-SM-48, FPR9K-SM-56 |
| **Legacy** | 7010, 7020, 7030, 7050, 7110, 7115, 7120, 7125 (Firepower 7000 series) |
| **Legacy** | 8120, 8130, 8140, 8250, 8260, 8270, 8350, 8360, 8370, 8390 (Firepower 8000 series) |
| **New-gen** | FPR1010, FPR1120, FPR1140, FPR1150 |
| **New-gen** | FPR3105, FPR3110, FPR3120, FPR3130, FPR3140 |
| **New-gen** | All CSF models (CSF220, CSF240, CSF260, CSF1210, CSF1220, CSF1230, CSF1240, CSF1250, CSF1260, CSF4215, CSF4225, CSF4245, CSF6120, CSF6130, CSF6160, CSF6170) |
| **New-gen (planned)** | CSF2320, CSF2330, CSF2340, CSF3360, CSF3380, CSF4310, CSF4320, CSF4340 (Holborn — not yet in bookings data) |

### 3.2 Performance Tier Classification

| Tier | Platforms |
|---|---|
| **Ultra Low End** | CSF220, CSF240, CSF260 |
| **Low End** | ASA5505, ASA5506, FPR1010 |
| **Low/Mid Range** | FPR1120, FPR1140, FPR1150, CSF1210–CSF1260, ASA5508, ASA5510, ASA5512, ASA5515, ASA5516, ASA5518 |
| **Mid Range** | 7010–7125 (FP7K), ASA5520, ASA5525, ASA5540, ASA5545, ASA5550, ASA5555, FPR2110–FPR2140, FPR3105–FPR3140, *CSF2320–CSF2340 (planned, WAN edge)*, *CSF3360–CSF3380 (planned, enterprise perimeter)* |
| **High End** | 8120–8390 (FP8K), ASA5580, ASA5585, FPR4110–FPR4150, CSF4215, CSF4225, CSF4245, *CSF4310–CSF4340 (planned, core/DC)* |
| **Ultra High** | FPR9K-SM-24/36/40/44/48/56, CSF6120, CSF6130, CSF6160, CSF6170 |

**Note:** ASAMID spans two performance tiers — ASA5508–5518 are Low/Mid Range, while ASA5520–5555 are Mid Range. Distinguish by model number, not product family.

### 3.3 Product Family → Platform Mapping

| Family | Base Models |
|---|---|
| ASALOW | ASA5505, ASA5506 |
| ASAMID | ASA5508, ASA5510, ASA5512, ASA5515, ASA5516, ASA5518, ASA5520, ASA5525, ASA5540, ASA5545, ASA5550, ASA5555 |
| ASAHIGH | ASA5580, ASA5585 |
| FPMID | 7010, 7020, 7030, 7050, 7110, 7115, 7120, 7125 |
| FPHIGH | 8120, 8130, 8140, 8250, 8260, 8270, 8350, 8360, 8370, 8390 |
| FPRLOW | FPR1010, FPR1120, FPR1140, FPR1150 |
| FPRMID | FPR2110, FPR2120, FPR2130, FPR2140 |
| FPRMID3 | FPR3105, FPR3110, FPR3120, FPR3130, FPR3140 |
| FPRHIGH | FPR4110, FPR4112, FPR4115, FPR4120, FPR4125, FPR4140, FPR4145, FPR4150 |
| CSF200 | CSF220, CSF240, CSF260 |
| CSF1200 | CSF1210, CSF1220, CSF1230, CSF1240, CSF1250, CSF1260 |
| CSF4200 | CSF4215, CSF4225, CSF4245 |
| CSF6100 | CSF6120, CSF6130, CSF6160, CSF6170 |
| FPRUHI | FPR9K-SM-24, FPR9K-SM-36, FPR9K-SM-40, FPR9K-SM-44, FPR9K-SM-48, FPR9K-SM-56 |
| CSF2300 | CSF2320, CSF2330, CSF2340 *(planned — Holborn, replaces FPR3100 Low)* |
| CSF3300 | CSF3360, CSF3380 *(planned — Holborn, replaces FPR3100 High)* |
| CSF4300 | CSF4310, CSF4320, CSF4340 *(planned — Holborn, replaces CSF4200)* |

---

## 4. Software Subscription Structure

### 4.1 Which Firewalls Have Subscriptions

**Only FTD-image firewalls carry threat/malware/URL subscriptions.** ASA-image firewalls do not.

To determine if a hardware unit has subscriptions, check the image classification (Section 1.3). PIDs with `-NGFW`, `-TD`, `-FTD`, or `-NGIPS` suffixes are FTD and carry subscriptions. PIDs with `-ASA` or no image suffix are ASA and do not.

**Implication:** When analyzing subscription attach rates or renewal data, always scope to FTD hardware. Including ASA-image units in the denominator will deflate attach rates.

### 4.2 Subscription PID Pattern

Subscription PIDs follow: `L-{platform}T-{tier}-{term}`

| Component | Example | Meaning |
|---|---|---|
| `L-` | Prefix | License indicator |
| `{platform}` | `FPR2110` | Hardware platform |
| `T` | After platform | Threat (base feature) |
| `-{tier}` | `-TMC` | Feature tier (see below) |
| `-{term}` | `-1Y`, `-3Y`, `-5Y` | Subscription term |

Full example: `L-FPR2110T-TMC-3Y` = FPR2110 Threat+Malware+URL, 3-year term.

### 4.3 Subscription Tier Hierarchy

| Tier | Features | PID Contains |
|---|---|---|
| **T** | IPS only (base threat protection) | `T-T-` |
| **TM** | IPS + Malware Defense (AMP) | `T-TM-` |
| **TC** | IPS + URL Filtering | `T-TC-` |
| **TMC** | IPS + Malware + URL Filtering (full suite) | `T-TMC-` |

**Tier equivalences (must be consolidated in analysis):**
- **T = TA** — TA adds AnyConnect VPN but is the same threat tier
- **TMC = TAMC** — TAMC adds AnyConnect but is the same feature set

**Tier ordering for upgrade/downgrade analysis:** T < TM = TC < TMC

### 4.4 Component Purchasing

Customers may purchase subscription features as **separate line items** instead of a bundled tier:

| Purchased Separately | Effective Tier |
|---|---|
| T + AMP (standalone Malware) + URL (standalone URL Filtering) | TMC |
| T + AMP | TM |
| T + URL | TC |
| T only | T |

**How to handle:** When determining a customer's effective subscription tier, combine all subscription components per SAV. Look for standalone AMP and URL PIDs on the same SAV in addition to the base T/TM/TC/TMC subscription.

**Standalone component PID patterns:**
- AMP/Malware: PIDs containing `AMP` or `MALWARE` in subscription context
- URL Filtering: PIDs containing `URL` in subscription context

### 4.5 Extracting Platform from Subscription PIDs

Use regex: `L-(FPR\d{4}|ASA\d{4}|CSF\d{4})` to extract the platform from a subscription PID.

Example: `L-FPR2110T-TMC-3Y` → `FPR2110`

---

## 5. Term & Content (T&C) Reporting Rules

This section defines how to calculate Term & Content (T&C) related product bookings dollars and unit quantities.

### 5.1 T&C Product Families

Only the following product families are considered for T&C reporting:

| Category | Product Families |
|---|---|
| **AMP** | AMP, AMPASAS, AMPFPR |
| **Threat (TA)** | TA, TALOW, TAMID, TAHI, TAF7K, TAF8K |
| **Threat + URL (TAC)** | TAC, TACLOW, TACMID, TACHI, TACF7K, TACF8K, TACOA, TACAOA, TACFOA |
| **Threat + AMP (TAM)** | TAM, TAMLOW, TAMMID, TAMHI, TAMF7K, TAMF8K, TAMOA, TAMAOA, TAMFOA |
| **Threat + AMP + URL (TAMC)** | TAMC, TAMCLOW, TAMCMID, TAMCHI, TAMCF7K, TAMCF8K, TAMCOA, TAMCAOA, TAMCFOA |

### 5.2 Content Type Classification

Content type is determined by product family. For AMPASAS and AMPFPR, content type is derived from the product name or parent product name pattern (see Section 5.4 Step 3).

| Content Type | Product Families |
|---|---|
| **Threat** | TA, TALOW, TAMID, TAHI, TAF7K, TAF8K |
| **Threat + URL** | TAC, TACLOW, TACMID, TACHI, TACF7K, TACF8K, TACOA, TACFOA, TACAOA *(default; override to Stand Alone URL if parent product name contains "-URL-")* |
| **Threat + AMP** | TAM, TAMLOW, TAMMID, TAMHI, TAMF7K, TAMF8K, TAMOA, TAMFOA, TAMAOA |
| **Threat + AMP + URL** | TAMC, TAMCLOW, TAMCMID, TAMCHI, TAMCF7K, TAMCF8K, TAMCOA, TAMCFOA, TAMCAOA |
| **Stand Alone AMP** | AMPASAS, AMPFPR — product name or parent product name contains `-AMP-` |
| **Stand Alone URL** | TAC* families — parent product name contains `-URL-` (overrides Threat + URL) |

### 5.3 T&C Bookings Dollars

When calculating T&C-related bookings dollars, include all dollar amounts associated with the product families listed in Section 5.1. No division or adjustment is needed for dollar amounts.

### 5.4 T&C Bookings Unit Quantities

Unit quantity calculation varies by product family group. Apply the following steps based on the product family.

#### Step 1 — TA / TAC / TAM / TAMC Families (Non-OA)

**Applies to:** TA, TALOW, TAMID, TAHI, TAF7K, TAF8K, TAC, TACLOW, TACMID, TACHI, TACF7K, TACF8K, TAM, TAMLOW, TAMMID, TAMHI, TAMF7K, TAMF8K, TAMC, TAMCLOW, TAMCMID, TAMCHI, TAMCF7K, TAMCF8K

**Rules:**
- Only count unit quantities where the **parent product name** contains `1Y`, `3Y`, `5Y`, or `E2-SEC-SFW`
- Report quantities as-is (no division)
- For TAC* families: default content type is Threat + URL. **Exception:** if the parent product name contains `-URL-`, classify as **Stand Alone URL**

#### Step 2 — OA Families (TACOA / TAMOA / TAMCOA Groups)

**Applies to:** TACOA, TACAOA, TACFOA, TAMOA, TAMAOA, TAMFOA, TAMCOA, TAMCAOA, TAMCFOA

**Rules:**
- Only count unit quantities where the **parent product name** contains `1Y`, `3Y`, `5Y`, or `E3-SEC-SFW`
- **Division factors:**
  - TACOA, TACAOA, TACFOA, TAMOA, TAMAOA, TAMFOA → **divide unit quantities by 2**
  - TAMCOA, TAMCAOA, TAMCFOA → **divide unit quantities by 3**
- For TACOA/TACAOA/TACFOA families: default content type is Threat + URL. **Exception:** if the parent product name contains `-URL-`, classify as **Stand Alone URL**

#### Step 3 — AMP Families (AMPASAS / AMPFPR)

**Applies to:** AMPASAS, AMPFPR

**Rules:**
- Only count unit quantities where the **parent product name** contains `1Y`, `3Y`, `5Y`, or `E3-SEC-SFW`
- Check **both** the product name and parent product name to determine content type and division factor:

| Pattern in Product Name or Parent Product Name | Division | Content Type |
|---|---|---|
| `-AMP-` | As-is (divide by 1) | Stand Alone AMP |
| `-T-` or `-TA-` | As-is (divide by 1) | Threat |
| `-TC-` or `-TAC-` | Divide by 2 | Threat + URL |
| `-TM-` or `-TAM-` | Divide by 2 | Threat + AMP |
| `-TMC-` or `-TAMC-` or `TMC` (without surrounding dashes, e.g., `SWOA-E-FP4200TMC-M`) | Divide by 3 | Threat + AMP + URL |

**Note:** `-URL-` does **not** apply to AMPASAS/AMPFPR. Stand Alone URL classification only applies to TAC* families.

### 5.5 T&C Platform Mapping

Use the following table to map product names or parent product names to platforms. Search for the model number within the product name or parent product name using wildcards before and after the model number.

| Range | Platform | Product Family | Models |
|---|---|---|---|
| Ultra Low End | CSF200 | CSF200 | 220, 240, 260 |
| Low End | Legacy (55xx) | ASALOW | 5505, 5506 |
| Low End | FPRLOW (1010) | FPRLOW | 1010 |
| Low/Mid Range | FPRLOW (1100) | FPRLOW | 1120, 1140, 1150 |
| Low/Mid Range | CSF1200 | CSF1200 | 1210, 1220, 1230, 1240, 1250, 1260 |
| Low/Mid Range | Legacy (55xx) | ASAMID | 5508, 5510, 5512, 5515, 5516, 5518 |
| Mid Range | Legacy (FP7K) | FPMID | 7010, 7020, 7030, 7050, 7110, 7115, 7120, 7125 |
| Mid Range | Legacy (55xx) | ASAMID | 5520, 5525, 5540, 5545, 5550, 5555 |
| Mid Range | FPRMID (2100) | FPRMID | 2110, 2120, 2130, 2140 |
| Mid Range | FPRMID3 (3100) | FPRMID3 | 3105, 3110, 3120, 3130, 3140 |
| High End | Legacy (FP8K) | FPHIGH | 8120, 8130, 8140, 8250, 8260, 8270, 8350, 8360, 8370, 8390 |
| High End | Legacy (55xx) | ASAHIGH | 5580, 5585 |
| High End | FPRHIGH (4100) | FPRHIGH | 4110, 4112, 4115, 4120, 4125, 4140, 4145, 4150 |
| High End | CSF4200 | CSF4200 | 4215, 4225, 4245 |
| Ultra High | FPRUHI (9300) | FPRUHI | 9K-24, 9K-36, 9K-40, 9K-44, 9K-48, 9K-56 |
| Ultra High | CSF6100 | CSF6100 | 6120, 6130, 6160, 6170 |

---

## 6. Firewall Management (MGT) Reporting Rules

These rules apply when reporting on Firewall Management (MGT) bookings data. The source file contains the following columns: **Master Group**, **Product Family**, **Product Name**, **Derived Quantity**, **Net Price**.

### 6.1 Platform and Product Family Mapping

Only consider rows belonging to the product families listed below. Map each product family to its platform:

| Platform | Product Families |
|---|---|
| **CDO** | CDO, CDOA, CDOFED |
| **FMC** | FS, FSIGHT |
| **CSM** | CSMGR |

### 6.2 Dollars

For dollars, sum the **Net Price** for all product IDs/product names under the product families defined in Section 6.1. No additional filtering applies.

### 6.3 Unit Counts (FMC Platform Only)

Unit counts only apply to the **FMC platform** (product families: FS, FSIGHT). Only count rows where the **Product Name** contains **all** of the following:

1. One of these model identifiers: `1000`, `1600`, `1700`, `2500`, `2600`, `2700`, `2800`, `4500`, `4600`, `4700`, `1500`, `2000`, `3500`, `4000`, `750`, `KVM`, `VMW`
2. `-K9` anywhere in the Product Name

### 6.4 Unit Classification (Physical vs. Virtual)

After applying Section 6.3, classify each qualifying product as follows:

| Classification | Condition |
|---|---|
| **Physical** | Product Name contains a numeric model number |
| **Virtual** | Product Name contains `KVM` or `VMW` |

**Note:** A product name cannot be both Physical and Virtual. `KVM`/`VMW` takes precedence — if a product name contains both a numeric model number and `KVM` or `VMW`, classify as **Virtual**.

### 6.5 Excluded Product Families

The following product families appear in the source data but are **not** included in MGT reporting (exclude from both dollars and units):

- SEC5WPA
- SAASWPA
- SECELA5
- SECELA6

---

## 7. Cisco Fiscal Calendar

### 6.1 Fiscal Year Structure

Cisco's fiscal year starts in **late July/early August** and runs through **late July** of the following calendar year.

| Fiscal Quarter | Approximate Calendar Dates |
|---|---|
| Q1 (e.g., FY26 Q1) | August – October |
| Q2 | November – January |
| Q3 | February – April |
| Q4 | May – July |

### 6.2 Date Range Formats

| Format | Example | Interpretation |
|---|---|---|
| Fiscal Year | `2026` | FY2026 |
| Fiscal Quarter | `2026Q3` or `20263` | FY2026, Quarter 3 |
| Fiscal Period | `202609` | FY2026, fiscal month code 09 = April |
| Fiscal Week | `2026091` | FY2026, month 09 (April), week 1 |
| Fiscal Day | `20260913` | FY2026, month 09 (April), week 1, day 3 |

### 6.3 Fiscal Month Codes

Cisco fiscal year starts in August (code 01):

| Calendar Month | Fiscal Month Code |
|---|---|
| August | 01 |
| September | 02 |
| October | 03 |
| November | 04 |
| December | 05 |
| January | 06 |
| February | 07 |
| March | 08 |
| April | 09 |
| May | 10 |
| June | 11 |
| July | 12 |

### 6.4 Quarter-End Dates (Approximate)

| Quarter | End Date |
|---|---|
| FY25 Q1 | Oct 26, 2024 |
| FY25 Q2 | Jan 25, 2025 |
| FY25 Q3 | Apr 26, 2025 |
| FY25 Q4 | Jul 26, 2025 |
| FY26 Q1 | Oct 25, 2025 |
| FY26 Q2 | Jan 31, 2026 |
| FY26 Q3 | Apr 25, 2026 |
| FY26 Q4 | Jul 25, 2026 |

**Quarter ID formats** vary by data source:
- `20261` or `2026Q1` — both mean FY26 Q1
- Normalize before joining across datasets

---

## 8. Data Source Reference

### 8.1 Vitals Installed Base (`Vitals IB.csv`)

| Property | Value |
|---|---|
| **What** | Cisco Ready Report — all firewalls with active support contract |
| **Encoding** | Latin-1 (not UTF-8) |
| **Granularity** | One row per serial number per SAVM association |
| **Rows** | ~206K raw, ~194K after serial dedup |
| **Dedup needed** | Yes — same serial can appear under multiple SAVMs (parent/child hierarchy). Assign each serial to the SAVM with the most total serials. ~4.4% inflation without dedup. |

**Key columns:**

| Column | Purpose |
|---|---|
| `SERIAL_NUMBER` | Unique device identifier; dedup key |
| `PRODUCT_ID_FW` | Full hardware PID (apply base model extraction) |
| `ITEM_QUANTITY_FW` | Quantity per row (usually 1) |
| `SAVM_GROUP_ID` | Customer identifier — primary join key to other datasets |
| `SAVM Name` | Customer display name |
| `Covered Line End Date` | Support contract expiry — used for booking windows, high-priority flagging |
| `SL1` | Geo: Americas, EMEA, APJC |
| `SL2` | Sub-geo |
| `Segment` | Public Sector, Commercial, Enterprise, Service Provider, SMB, Other |
| `Engagement Lead` | GSSO HW Only, SDR, GSSO, Partner |
| `Product ID2` | Associated software subscription PID (informational — may be blank) |
| `PRODUCT_LIST_PRICE` | List price on the IB asset |
| `PRODUCT_NET` | Net price on the IB asset |

### 8.2 Product Bookings (`Bookings data.csv`)

| Property | Value |
|---|---|
| **What** | Bookings report for relevant firewall PIDs |
| **Encoding** | UTF-16 LE, tab-separated, CRLF line terminators |
| **Format** | Long format with `Measure Names` / `Measure Values` — requires pivot |
| **Rows** | Variable (~230K+) |

**Key columns:**

| Column | Purpose |
|---|---|
| `Savm Group Id` | Customer identifier — joins to IB |
| `Fiscal Quarter Id` | e.g., `2025Q3` or `20253` |
| `Product Name` | Full PID of the booked product |
| `Measure Names` | `Derived Quantity` or `Net Price` |
| `Measure Values` | The numeric value |

**Critical: SAV -999 exclusion.** This is an unassigned catch-all bucket (~40K rows, ~17.4% of raw data) that does not represent a real customer. Always exclude `Savm Group Id = -999` before analysis. Without this, phantom units inflate counts and distort averages.

**Pivot pattern:** To get one row per SAV × Quarter × Product with both quantity and price:
```
Filter: Measure Names in ['Derived Quantity', 'Net Price']
Pivot: index=[Savm Group Id, Fiscal Quarter Id, Product Name],
       columns=Measure Names, values=Measure Values
```

### 8.3 Full NetSec Bookings (`NetSec bookings all.csv`)

| Property | Value |
|---|---|
| **What** | Complete NetSec bookings export — all HW and SW PIDs |
| **Encoding** | Standard CSV (comma-separated, quoted fields) |
| **Rows** | ~4M |
| **Time range** | FY21 through current quarter |
| **Load time** | ~15-20 seconds |

**Key columns:**

| Column | Purpose |
|---|---|
| `SAV ID` | Customer identifier — joins to IB's `SAVM_GROUP_ID` |
| `Sales Level 1` | Geo |
| `Fiscal Quarter ID` | e.g., `2025Q3` |
| `Product Classification` | `Hardware` or `Software` |
| `Product ID` | Full PID |
| `Item Type` | Includes `ATO MODEL` and others |
| `Cisco Bookings Net` | Net booking value |
| `Cisco Bookings Quantity` | Quantity booked |

**Important — Quantity methodology difference:** This file uses `Cisco Bookings Quantity`, while `Bookings data.csv` uses `Derived Quantity`. These are different counting methodologies with a **~17% discrepancy** on overlapping data. Do not mix them in the same calculation without accounting for this. When supplementing one source with the other, keep quantities from separate sources isolated.

### 8.4 Renewal Data Export (`Renewal data export.csv`)

| Property | Value |
|---|---|
| **What** | Software subscription renewal pipeline from SFDC |
| **Encoding** | Latin-1 (not UTF-8) |
| **Rows** | ~30K |
| **Granularity** | One row per renewal opportunity line |

**Key columns:**

| Column | Purpose |
|---|---|
| `Product ID` | Subscription PID (e.g., `L-FPR2110T-TMC-1Y`) |
| `SAV ID` | Customer identifier — joins to IB |
| `SAV Name` | Customer display name |
| `SFDC Opportunity Stage` | e.g., `6 - Closed Won`, `6 - Closed Lost`, `6 - Closed Cancelled` |
| `Contract Term End Quarter` | Numeric fiscal quarter (e.g., `20261` = FY26 Q1) |
| `TCV` | Total Contract Value |
| `ACV` | Annual Contract Value |
| `Attrition Reason` | High-level attrition category |
| `Attrition Detail` | Specific reason — `Product Refresh/Trade-In` and `LDOS` are significant for strategic attrition analysis |
| `Refresh Purchased on Same SAV` | Source system's SAV-level refresh flag (`Yes`/`No`) — coarser than platform-level matching |

**Stage classification:**

| SFDC Stage | Category |
|---|---|
| `6 - Closed Won` | Renewed |
| `6 - Closed Lost` | Lost |
| `6 - Closed Cancelled` | Cancelled (typically grouped with Lost) |
| Any other stage | In-Flight (not yet decided) |

**Caution on in-flight data:** Quarters with high in-flight percentages (especially future quarters) are unreliable for renewal rate analysis. Scope to quarters where most outcomes are decided.

### 8.5 List Price Behavior

List prices are recorded at the time of booking and reflect the price schedule in effect at that point. The same Product ID may carry different list prices across fiscal periods (e.g., $100 in FY26 Q2, $120 in FY26 Q3 after a price update). This is system-correct behavior, not a data quality issue.

**Applies to:** `PRODUCT_LIST_PRICE` in Vitals IB (§8.1), and any list price field in bookings exports.

### 8.6 Discount Calculation Guidelines

- **Per-transaction discount:** `1 - (net_price / list_price)` is valid because both values correspond to the same point-in-time price schedule.
- **Cross-period comparison caveat:** If list price changes between periods, discount % alone is insufficient — a "stable" 40% discount can mean different net dollar amounts pre- and post-price change. Always pair discount % with absolute net price when comparing across time.
- **Never retroactively apply current list prices** to historical bookings — use the list price captured with each transaction.
- **Normalization for trending:** When trending discount rates across quarters, note any known list price changes in the period. Consider grouping analysis into price-regime windows (periods where list price stayed constant) to isolate true discount behavior from price schedule changes.

---

## 9. Common Join Patterns

### 9.1 Customer Identifier

The primary customer key is **SAVM Group ID** (also called **SAV ID** in some exports).

| Dataset | Column Name |
|---|---|
| Vitals IB | `SAVM_GROUP_ID` |
| Bookings data | `Savm Group Id` |
| NetSec bookings | `SAV ID` |
| Renewal data | `SAV ID` |

**All refer to the same entity.** Strip whitespace from column names before joining (`columns.str.strip()`) — some exports have trailing spaces.

### 9.2 Serial Number Deduplication

**Problem:** A single firewall serial can appear under multiple SAVMs (parent/child hierarchy, partner relationships). Without dedup, IB unit counts are inflated by ~4.4%.

**Solution:** Assign each serial to the SAVM with the most total serials (largest customer wins):
1. Count serials per SAVM
2. Merge count back to IB
3. Sort by count descending
4. `drop_duplicates(subset='SERIAL_NUMBER', keep='first')`

### 9.3 Platform Extraction from Subscription PIDs

To join subscription data to hardware platforms, extract the platform from the subscription PID:

```python
import re
def extract_renewal_platform(pid):
    m = re.search(r'L-(FPR\d{4}|ASA\d{4}|CSF\d{4})', str(pid))
    return m.group(1) if m else None
```

Example: `L-FPR2110T-TMC-3Y` → `FPR2110`

---

## 10. Required Data Fields

The following fields must be present in the data file for the rules in this guide to function correctly.

| Field | Required | Used For |
|---|---|---|
| Product Family | Required | All rules — primary filter for which rows to process |
| Product ID (PID) | Required | Firewall type classification (ASA/FTD/FPS), FPRUHI PID list, exclusion checks |
| Product Name | Required | AMP content type detection (-AMP-, -T-, -TC-, etc.), exclusion check for STACK |
| Parent Product Name | Required | T&C unit eligibility (1Y/3Y/5Y/E2-SEC-SFW/E3-SEC-SFW), content type override (-URL-), AMP division factor, platform mapping |
| Item Type Code | Required | Firewall unit count rules — filter to ATO MODEL rows (except FPRUHI) |
| Bookings Dollars | Required | T&C bookings dollar totals |
| Unit Quantity | Required | T&C unit counts (with division logic for OA and AMP families) |
| Date Range / Period | Optional | Grouping and display of results by fiscal year, quarter, period, week, or day |

---

## 11. Common Pitfalls

### 11.1 File Encoding

| File | Encoding | What Happens If Wrong |
|---|---|---|
| Vitals IB.csv | **Latin-1** | UnicodeDecodeError on special characters (smart quotes, accents in customer names) |
| Renewal data export.csv | **Latin-1** | Same — byte `0x92` (smart quote) fails in UTF-8 |
| Bookings data.csv | **UTF-16 LE** (tab-separated) | Garbled output or parse failure. Use `encoding='utf-16'` and `sep='\t'` |
| NetSec bookings all.csv | **UTF-8** (standard CSV) | Usually works with defaults |

### 11.2 SAV -999

The bookings data contains SAV -999 as an unassigned catch-all bucket. It represents ~17% of raw rows and inflates every metric it touches. **Always exclude it.**

### 11.3 Column Name Whitespace

Some CSV exports have trailing spaces in column headers. Always strip: `df.columns = df.columns.str.strip()`

### 11.4 Double-Counting from Serial/SAV Hierarchy

Without serial dedup, the same physical firewall appears under multiple SAVMs. This inflates IB counts by ~4.4%. Always dedup before analysis (see Section 9.2).

### 11.5 Quantity Methodology Mixing

`Derived Quantity` (Bookings data) and `Cisco Bookings Quantity` (NetSec) differ by ~17% on overlapping data. They use different counting methodologies. Never average or sum across both without isolating the source.

### 11.6 ASA-Image Units in Subscription Analysis

ASA-image firewalls don't have subscriptions. Including them when calculating subscription attach rates produces artificially low numbers. Always filter to FTD-image hardware first (Section 1.3).

### 11.7 Old-Gen vs New-Gen Subscription Mixing

When analyzing subscription tier distributions on new-gen hardware, filter to new-gen platform subscription PIDs only. A SAV may have both old-gen subscriptions (renewing on legacy hardware) and new-gen subscriptions (on refreshed hardware). Mixing them produces misleading tier distributions.

### 11.8 Multi-Year Renewal Accumulation

When comparing subscription volumes across time windows, note that longer windows accumulate more renewals mechanically. A 5-year window for legacy subscriptions vs a 2-year window for new-gen will inflate legacy rates. Always normalize by time period.

### 11.9 Refresh Mapping Scope

Not all platforms have defined refresh paths. Platforms past LDOS (ASA5515, ASA5525, ASA5545, ASA5555) are intentionally excluded from most refresh mappings. Virtual firewalls (ASAV, FTDv), management appliances (FMC, SNS), and industrial models (ISA-3000) are also out of scope.

### 11.10 T&C Unit Division Factors

Forgetting to apply division factors for OA and AMP families is a common error that inflates T&C unit counts. Always check the product family group (Section 5.4) and apply the correct divisor before aggregating.

### 11.11 T&C Parent Product Name Filtering

T&C unit quantities must only be counted when the parent product name contains a term indicator (`1Y`, `3Y`, `5Y`, `E2-SEC-SFW`, or `E3-SEC-SFW`). Omitting this filter includes non-subscription line items and inflates unit counts.

### 11.12 Stand Alone URL Override

TAC* family rows default to "Threat + URL" content type, but if the parent product name contains `-URL-`, the content type must be overridden to "Stand Alone URL". Missing this override double-counts URL as both bundled and standalone.

### 11.13 List Price Changes Over Time

List prices are time-stamped to the booking date. Using a single "current" list price across historical bookings produces incorrect discount percentages — discounts will appear artificially high for periods before a price increase and artificially low for periods after a price decrease. Always use the list price recorded with each booking row. See §8.5–8.6 for full guidance.
