### Show monthly revenue trend
For this question, the SQL should generate month-wise aggregated data (GROUP BY month).
Instead, it is returning invoice-level records, so the UI planner doesn't receive the correct 
data needed to generate a monthly trend chart.

`SELECT
    si.name AS invoice_no,
    si.customer,
    si.posting_date,
    si.grand_total,
    si.outstanding_amount,
    si.status
FROM tabSales Invoice si
WHERE si.docstatus = 1
ORDER BY si.outstanding_amount DESC;`


`SELECT
    DATE_FORMAT(posting_date,'%Y-%m') AS month,
    SUM(grand_total) AS revenue
FROM tabSales Invoice
WHERE docstatus = 1
GROUP BY month
ORDER BY month;`


### 2 Compare sales by product category

The SQL should join the item table and aggregate by product category, something like:

`SELECT
    sii.item_group AS product_category,
    SUM(sii.amount) AS total_sales
FROM tabSales Invoice si
JOIN tabSales Invoice Item sii
    ON sii.parent = si.name
WHERE si.docstatus = 1
GROUP BY sii.item_group
ORDER BY total_sales DESC;`

`SELECT
    si.name,
    si.customer,
    si.posting_date,
    si.grand_total,
    si.outstanding_amount,
    si.status
FROM tabSales Invoice`