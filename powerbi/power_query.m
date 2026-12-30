// Power BI Desktop > Get data > Blank query > Advanced Editor. One query per block; name each as shown.

// Query: DataFolder   (text value: edit to your local path, keep the trailing backslash)
"C:\sales_project\data\clean\"

// Query: sales_fact
let
    Source = Csv.Document(File.Contents(DataFolder & "sales_fact.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Head = Table.PromoteHeaders(Source),
    Typed = Table.TransformColumnTypes(Head, {
        {"order_item_id", Int64.Type}, {"order_id", type text}, {"product_id", type text}, {"customer_id", type text},
        {"order_date", type date}, {"region", type text}, {"status", type text}, {"quantity", Int64.Type},
        {"unit_price", type number}, {"discount", type number}, {"gross_sales", type number},
        {"net_sales", type number}, {"cost", type number}, {"profit", type number}}, "en-US"),
    Slim = Table.RemoveColumns(Typed, {"product_name", "category", "list_price", "unit_cost", "segment"})
in
    Slim

// Query: DimProduct
let
    Source = Csv.Document(File.Contents(DataFolder & "products.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Typed = Table.TransformColumnTypes(Table.PromoteHeaders(Source),
        {{"product_id", type text}, {"product_name", type text}, {"category", type text},
         {"list_price", type number}, {"unit_cost", type number}}, "en-US")
in
    Typed

// Query: DimCustomer
let
    Source = Csv.Document(File.Contents(DataFolder & "customers.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Typed = Table.TransformColumnTypes(Table.PromoteHeaders(Source),
        {{"customer_id", type text}, {"customer_name", type text}, {"region", type text},
         {"state", type text}, {"signup_date", type date}, {"segment", type text}}, "en-US")
in
    Typed
