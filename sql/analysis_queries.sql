-- 1. KPI: Total Revenue & Average Order Value
SELECT 
    COUNT(DISTINCT OrderID) as TotalOrders,
    SUM(Revenue) as TotalRevenue,
    AVG(Revenue) as AOV
FROM fact_sales;

-- 2. KPI: Monthly Revenue Growth
WITH MonthlySales AS (
    SELECT 
        strftime('%Y-%m', OrderDate) as SalesMonth,
        SUM(Revenue) as Revenue
    FROM fact_sales
    GROUP BY 1
)
SELECT 
    SalesMonth,
    Revenue,
    (Revenue - LAG(Revenue) OVER (ORDER BY SalesMonth)) / LAG(Revenue) OVER (ORDER BY SalesMonth) * 100 as GrowthPercent
FROM MonthlySales;

-- 3. Analysis: Regional Performance vs Targets
WITH RegionalSales AS (
    SELECT 
        r.RegionName,
        strftime('%Y-%m', s.OrderDate) as Month,
        SUM(s.Revenue) as ActualRevenue
    FROM fact_sales s
    JOIN dim_region r ON s.RegionID = (SELECT RegionID FROM dim_customer WHERE CustomerID = s.CustomerID) -- Linking via Customer usually, or direct if available. Schema has CustomerID in Sales. Customer has RegionID.
    GROUP BY 1, 2
),
RegionalTargets AS (
    SELECT 
        r.RegionName,
        strftime('%Y-%m', t.Month) as Month,
        SUM(t.RevenueTarget) as TargetRevenue
    FROM fact_targets t
    JOIN dim_region r ON t.RegionID = r.RegionID
    GROUP BY 1, 2
)
SELECT 
    rs.RegionName,
    rs.Month,
    rs.ActualRevenue,
    rt.TargetRevenue,
    (rs.ActualRevenue - rt.TargetRevenue) as Variance
FROM RegionalSales rs
JOIN RegionalTargets rt ON rs.RegionName = rt.RegionName AND rs.Month = rt.Month
ORDER BY rs.RegionName, rs.Month;

-- 4. Analysis: Top 5 Product Categories by Margin
SELECT 
    p.Category,
    SUM(s.Revenue) as TotalRevenue,
    SUM(s.Margin) as TotalMargin,
    (SUM(s.Margin) / SUM(s.Revenue)) * 100 as MarginPercent
FROM fact_sales s
JOIN dim_product p ON s.ProductID = p.ProductID
GROUP BY 1
ORDER BY TotalMargin DESC;

-- 5. Analysis: Repeat Customer Rate
WITH CustomerOrders AS (
    SELECT 
        CustomerID,
        COUNT(OrderID) as OrderCount
    FROM fact_sales
    GROUP BY 1
)
SELECT 
    COUNT(CASE WHEN OrderCount > 1 THEN 1 END) as RepeatCustomers,
    COUNT(*) as TotalCustomers,
    CAST(COUNT(CASE WHEN OrderCount > 1 THEN 1 END) AS REAL) / COUNT(*) * 100 as RepeatRate
FROM CustomerOrders;
