// Requêtes Power Query (T20). Chaque bloc = une requête à créer.
// Voir README.md, étapes 2 et 3. Ne pas coller tout le fichier d'un coup.
//
// "en-US" est nécessaire : les CSV utilisent le point décimal (80.86),
// qu'un Windows en français ne lit pas correctement.

// ===== kpi_global =====
let
    Source = Csv.Document(File.Contents(DossierOutputs & "\kpi_global.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Entetes = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Types = Table.TransformColumnTypes(Entetes, {{"kpi", type text}, {"value", type number}}, "en-US")
in
    Types

// ===== kpi_funnel =====
let
    Source = Csv.Document(File.Contents(DossierOutputs & "\kpi_funnel.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Entetes = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Types = Table.TransformColumnTypes(Entetes, {{"step", Int64.Type}, {"stage", type text}, {"sessions", Int64.Type}, {"pct_of_views", type number}}, "en-US"),
    Etape = Table.AddColumn(Types, "etape", each if [stage] = "view" then "Vue" else if [stage] = "cart" then "Panier" else "Achat", type text)
in
    Etape

// ===== kpi_daily =====
let
    Source = Csv.Document(File.Contents(DossierOutputs & "\kpi_daily.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Entetes = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Types = Table.TransformColumnTypes(Entetes, {{"day", type date}, {"revenue", type number}, {"orders", Int64.Type}}, "en-US")
in
    Types

// ===== kpi_top_products =====
let
    Source = Csv.Document(File.Contents(DossierOutputs & "\kpi_top_products.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Entetes = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Types = Table.TransformColumnTypes(Entetes, {{"product_id", type text}, {"units", Int64.Type}, {"revenue", type number}}, "en-US")
in
    Types

// ===== customer_segments =====
let
    Source = Csv.Document(File.Contents(DossierOutputs & "\customer_segments.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Entetes = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Types = Table.TransformColumnTypes(Entetes, {{"user_id", type text}, {"recency", Int64.Type}, {"frequency", Int64.Type}, {"monetary", type number}, {"segment", type text}, {"description", type text}}, "en-US")
in
    Types

// ===== segment_profiles =====
let
    Source = Csv.Document(File.Contents(DossierOutputs & "\segment_profiles.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Entetes = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Types = Table.TransformColumnTypes(Entetes, {{"segment", type text}, {"description", type text}, {"customers", Int64.Type}, {"recency", type number}, {"frequency", type number}, {"monetary", type number}}, "en-US")
in
    Types

// ===== info_source =====
let
    Source = #table(type table [mention = text], {{if TypeDonnees = "test" then "DONNÉES DE TEST" else "Données réelles"}})
in
    Source
