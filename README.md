# Library-Data-Analytics-project


A fully self-contained, interactive HTML dashboard built from real library circulation data — no server, no install, no dependencies. Just open `library_dashboard.html` in any browser.

---

## 📁 Project Files

| File | Description |
|------|-------------|
| `library_dashboard.html` | Standalone interactive dashboard (open directly in browser) |


---

## 📊 Dashboard Pages

The dashboard contains **6 report pages** matching the Power BI starter package layout:

| # | Page | Contents |
|---|------|----------|
| 1 | **Library Overview** | 6 KPI cards · loan status donut · monthly borrowings line · branch bar · genre demand · checkout channel |
| 2 | **Book Popularity** | Top 10 & Bottom 10 titles · top 10 authors · genre breakdown · renewals by title · detail table |
| 3 | **Borrowing Trends** | Monthly & yearly trends · day-of-week bar · checkout channel split |
| 4 | **Overdue & Fines** | Fine KPIs · loan status bars · overdue by branch · fines by month · days-overdue histogram · fine detail table |
| 5 | **Branch Performance** | Borrowings & fines by branch · genre stacked bar · loan status stacked bar · branch comparison matrix |
| 6 | **Member Behaviour** | Membership tier · age group · rating distribution · tier donut · gender breakdown |

---

## 🗂️ Dataset Profile

| Attribute | Value |
|-----------|-------|
| Source file | `Library_Circulation_Data.xlsx` |
| Sheet | `Circulation_Data` |
| Rows | 1,500 transactions |
| Columns | 39 |
| Date range | 2024-01-02 to 2026-11-20 |
| Unique books (ISBNs) | 50 |
| Unique authors | 48 |
| Unique members | 343 |
| Branches | 5 |

---

## 🏛️ Branches

| Branch | Borrowings |
|--------|-----------|
| Central Main Library | 582 |
| Northside Community Branch | 316 |
| Westend Tech & Media Hub | 278 |
| Eastside Family Library | 198 |
| University Academic Annex | 126 |

---

## 🎨 Theme

Colours sourced from `Library_Analytics_Theme.json`:

| Role | Colour |
|------|--------|
| Primary / Sidebar | `#1F4E79` (dark navy) |
| Accent | `#00A6A6` (teal) |
| Page background | `#F5F7FA` |
| Card background | `#FFFFFF` |
| Border | `#E2E8F0` |

---

## 📐 DAX Measures → Python

All Power BI DAX measures from `Library_DAX_Measures.txt` translated to pandas:

| DAX Measure | Python Equivalent |
|-------------|-------------------|
| `Total Book Borrowings` | `len(df)` |
| `Unique Books` | `df["ISBN"].nunique()` |
| `Unique Members` | `df["Member_ID"].nunique()` |
| `Currently Checked Out` | `(df["Loan_Status"] == "Checked Out").sum()` |
| `Overdue Transactions` | `(df["Loan_Status"] == "Overdue").sum()` |
| `Total Fine Amount` | `df["Fine_Amount_USD"].sum()` |
| `Unpaid Fine Amount` | `df[df["Fine_Paid"]=="No"]["Fine_Amount_USD"].sum()` |
| `Average Days Borrowed` | `df["Days_Borrowed"].mean()` |
| `Average Member Rating` | `df["Member_Rating_1_to_5"].mean()` |
| `Total Renewals` | `df["Renewals_Count"].sum()` |

---

## 🚀 How to Use

### Option A — HTML (no install required)
1. Clone or download this repository.
2. Open `library_dashboard.html` in any modern browser (Chrome, Edge, Firefox).
3. Use the sidebar to navigate between the 6 report pages.



## ⚠️ Data Quality Notes

- **2026 is a partial year** (data through Nov 20, 2026) — do not compare directly with full years.
- **Blank `Return_Date`** values indicate loans not yet returned — do not treat as errors.
- **Blank `Fine_Paid`** values mean no fine was applicable — do not convert to `"No"` automatically.
- **Member PII redacted** — `Member_Name` and `Member_Email` are excluded from all dashboard views.
- The dataset covers only books with at least one transaction; it does not represent the full catalogue.

---



