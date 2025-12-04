Param(
    [Parameter(Mandatory = $false)] [string] $DbHost = "localhost",
    [Parameter(Mandatory = $false)] [int]    $Port = 5432,
    [Parameter(Mandatory = $true)]  [string] $DatabaseName,
    [Parameter(Mandatory = $true)]  [string] $User,
    [Parameter(Mandatory = $true)]  [string] $Password,
    [Parameter(Mandatory = $false)] [string] $OutputDir = "test_outputs"
)

# Fail fast
$ErrorActionPreference = "Stop"

function Get-PsqlPath {
    $cmd = Get-Command "psql" -ErrorAction SilentlyContinue
    if ($cmd) { return $cmd.Source }
    $candidates = @()
    $candidates += Get-ChildItem -Path "C:\Program Files\PostgreSQL" -Filter "psql.exe" -Recurse -ErrorAction SilentlyContinue | Select-Object -ExpandProperty FullName
    $candidates += Get-ChildItem -Path "C:\Program Files (x86)\PostgreSQL" -Filter "psql.exe" -Recurse -ErrorAction SilentlyContinue | Select-Object -ExpandProperty FullName
    foreach ($c in $candidates) {
        if (Test-Path $c) { return $c }
    }
    throw "Required tool 'psql' not found in PATH. Please install PostgreSQL client (psql) or add it to PATH."
}

$psql = Get-PsqlPath

# Prepare output directory
if (-not (Test-Path $OutputDir)) {
    New-Item -ItemType Directory -Path $OutputDir | Out-Null
}

# Set password for libpq
$env:PGPASSWORD = $Password

$commonArgs = @(
    "-h", $DbHost,
    "-p", $Port,
    "-U", $User,
    "-d", $DatabaseName,
    "-v", "ON_ERROR_STOP=1",
    "-q"
)

Write-Host "==> Testing connectivity to database '$DatabaseName' on $($DbHost):$Port as '$User'..."
& $psql @commonArgs -c "SELECT current_database() AS db, current_user AS user, version() AS version;" | Tee-Object -FilePath (Join-Path $OutputDir "00_connection_check.txt")

Write-Host "==> Applying or verifying procedural objects (safe CREATE OR REPLACE)..."
& $psql @commonArgs -f "sql\procedures.sql" -o (Join-Path $OutputDir "01_procedures.out.txt")
& $psql @commonArgs -f "sql\triggers.sql"   -o (Join-Path $OutputDir "02_triggers.out.txt")
& $psql @commonArgs -f "sql\views.sql"      -o (Join-Path $OutputDir "03_views.out.txt")

Write-Host "==> Running grouped queries (read-only)..."
& $psql @commonArgs -f "sql\grouped_queries.sql" -o (Join-Path $OutputDir "10_grouped_queries.out.txt")

Write-Host "==> Running simple queries inside ROLLBACK and with triggers disabled (no data changes, no trigger side-effects)..."
$simpleWrapper = @"
SET session_replication_role = replica;
BEGIN;
\i sql/simple_queries.sql
ROLLBACK;
SET session_replication_role = DEFAULT;
"@
$simpleWrapperPath = Join-Path $env:TEMP "simple_wrapper_$(Get-Date -Format yyyyMMdd_HHmmss).sql"
Set-Content -Path $simpleWrapperPath -Value $simpleWrapper -Encoding UTF8
& $psql @commonArgs -f $simpleWrapperPath  -o (Join-Path $OutputDir "11_simple_queries_rolled_back.out.txt")

# For complex queries, wrap in a transaction and rollback to avoid mutating real data.
$complexWrapper = @"
BEGIN;
\i sql/complex_queries.sql
ROLLBACK;
"@
$complexWrapperPath = Join-Path $env:TEMP "complex_wrapper_$(Get-Date -Format yyyyMMdd_HHmmss).sql"
Set-Content -Path $complexWrapperPath -Value $complexWrapper -Encoding UTF8

Write-Host "==> Running complex queries inside a ROLLBACK transaction (no data changes will persist)..."
& $psql @commonArgs -f $complexWrapperPath -o (Join-Path $OutputDir "12_complex_queries_rolled_back.out.txt")

Write-Host "==> All done. Outputs saved to '$OutputDir'."

exit 0


