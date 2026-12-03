# File-priority signals

The single TSV block is the declarative input to `references/file-priority.md`.
Columns are stable signal ID, weight, category and ripgrep regular expression.
Expressions are case-sensitive. Alternatives in one expression share one signal ID.
Each signal contributes its weight once per file. Categories document the dictionary;
the queue also records the file-type priority and TARGET-relative path.

```tsv
RISK-001	10	injection	FromSqlRaw|ExecuteSqlRaw|executeQuery
RISK-002	5	injection	SqlCommand|DbCommand|createQuery
RISK-003	10	commands	Process[.]Start|ProcessStartInfo|child_process|subprocess[.]
RISK-004	10	deserialization	BinaryFormatter|TypeNameHandling|ObjectInputStream|pickle[.]loads
RISK-005	1	deserialization	Deserialize|JsonSerializer|JSON[.]parse
RISK-006	5	files	File[.](Open|ReadAll|Delete|WriteAll|Move|Copy)|FileStream
RISK-007	5	files	IFormFile|ZipFile|ExtractToDirectory|ExtractToFile
RISK-008	1	files	Path[.]Combine|Path[.]GetFullPath|path[.]join
RISK-009	5	network	HttpClient|HttpRequestMessage|WebClient|requests[.]|fetch[(]
RISK-010	5	authentication	AllowAnonymous|IsInRole|RequireAuthorization|ValidateToken
RISK-011	1	authentication	Authorize|ClaimsPrincipal|UserId|user_id
RISK-012	5	entry	Http(Get|Post|Put|Delete|Patch)|Map(Get|Post|Put|Delete|Patch)|app[.](get|post|put|delete)
RISK-013	1	entry	Controller|Request|Webhook|webhook|BackgroundService
RISK-014	10	xss	Html[.]Raw|MarkupString|innerHTML|dangerouslySetInnerHTML
RISK-015	5	cryptography	MD5|SHA1|Math[.]random|new Random[(]
RISK-016	1	cryptography	Aes|RSA|RandomNumberGenerator|CryptographicOperations
RISK-017	5	configuration	Password|password|Secret|secret|ApiKey|api_key|ConnectionString
RISK-018	5	configuration	UseCors|AddCors|AllowAnyOrigin|ServerCertificateCustomValidationCallback
RISK-019	1	privacy	LogInformation|LogDebug|ILogger|console[.]log|Telemetry
RISK-020	5	ai	ChatCompletion|ChatClient|ToolCall|FunctionCall|system_prompt
RISK-021	5	mobile	WebView|addJavascriptInterface|setJavaScriptEnabled|WKWebView
RISK-022	1	resilience	Task[.]Run|Parallel[.]|Retry|Timeout|RateLimit|CancellationToken
```

A hit is a scheduling hint. Applicability, source coverage, severity and findings
come from the normal audit roles. A zero score leaves the file eligible.
