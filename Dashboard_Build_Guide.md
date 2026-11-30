# Library Data Analytics – Power BI Starter Package

## Important file note
This package is Power BI Desktop-ready, but it is **not a compiled `.pbix` file**. A `.pbix` report must be created and saved in Microsoft Power BI Desktop. This package supplies the import-ready data, DAX measures, theme, and page-by-page build plan.

## Included files
- `Library_Circulation_Data.xlsx` – source data in an Excel table/sheet named `Circulation_Data`.
- `Library_DAX_Measures.txt` – DAX measures and optional calculated columns.
- `Library_Analytics_Theme.json` – theme file for consistent blue/teal styling.
- `Dashboard_Build_Guide.md` – six-page report layout and build instructions.

## Import into Power BI Desktop
1. Open Power BI Desktop.
2. Select **Get data > Excel workbook**.
3. Choose `Library_Circulation_Data.xlsx`.
4. Select the `Circulation_Data` sheet and choose **Load**.
5. In **Modeling > New measure**, copy the measures from `Library_DAX_Measures.txt` one at a time.
6. Select **View > Themes > Browse for themes** and import `Library_Analytics_Theme.json`.
7. Build the report pages using the guide.
8. Save the finished report as `Library_Data_Analytics.pbix`.

## Dataset profile (from the supplied file)
- Rows: 1,500
- Columns: 39
- Checkout date range: 2024-01-02 to 2026-11-20
- Unique ISBNs: 50
- Unique titles: 50
- Unique authors: 48
- Unique members: 343
- Branches: 5

## Data quality cautions
- Keep blank `Return_Date` values until you confirm the loan status and meaning; they may represent loans not yet returned or other cases.
- Do not convert blank `Fine_Paid` to `No` automatically. In this dataset, blanks may mean no fine/payment status is applicable.
- Validate unusually high `Days_Overdue` values before drawing operational conclusions.
- The data runs only through 20 November 2026, so 2026 is a partial year and should not be compared directly with complete years.
- The circulation table only includes books with transactions. A separate complete catalogue/inventory table is required to identify books never borrowed and to know total physical stock.
- `Unique Book Copies in Transactions` counts copy IDs that appear in transactions; it is not a count of all copies owned by the library.
- Do not publish member names, email addresses, or other personal information in a shared dashboard. Use aggregate member analysis.

## Recommended six report pages
### 1. Library Overview
KPI cards: Total Book Borrowings, Unique Books, Unique Members, Currently Checked Out, Overdue Transactions, Total Fine Amount.
Visuals: Loan Status donut, monthly borrowings line, branch borrowings bar, genre demand bar, checkout channel donut.

### 2. Book Popularity
Visuals: Top 10 Book Titles by Total Book Borrowings; Top 10 Authors; Borrowings by Genre; Bottom 10 Titles; Renewals by Title; Book Title detail table.
For Top/Bottom N: put the category field on the axis, the borrowings measure in Values, then use the visual filter pane > Top N > 10 > By value = Total Book Borrowings.

### 3. Borrowing Trends
Visuals: Borrowings by month (line), by year (column), by weekday (bar), checkout time (column), checkout channel (donut).
Use the Checkout_Date hierarchy or a proper Date table for time intelligence. Sort month labels by `Checkout Month Sort`.

### 4. Overdue & Fines
Visuals: loan status distribution, overdue transactions by branch, fine amount by month, Fine_Paid distribution, Days_Overdue distribution, fine detail table.
Separate current `Overdue` status from `Returned` transactions where `Days_Overdue` > 0.

### 5. Branch Performance
Visuals: borrowings by branch, fine amount by branch, genre by branch (stacked bar), loan status by branch (stacked column), branch comparison matrix.

### 6. Member Behaviour
Visuals: borrowings by Membership_Tier, member age group, rating distribution, membership tier distribution.
Do not show Member_Name or Member_Email in a report shared outside authorized staff.

## Suggested slicers
Checkout_Date, Branch_Name, Genre, Author, Loan_Status, Checkout_Channel, Membership_Tier.

## Book purchasing recommendation
Use Book_Title in a table with Total Book Borrowings, distinct Book_Copy_ID count, Renewals_Count, and branch demand. Treat high borrowing per observed copy as a signal for further review, not an automatic purchase instruction. Confirm actual owned stock and waiting-list data before recommending a quantity.
