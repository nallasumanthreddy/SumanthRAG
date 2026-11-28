# Milestone 4 evaluation sequence (protocol: docs/m4_protocol.md).
#   powershell -ExecutionPolicy Bypass -File scripts\run_m4.ps1 -Phase dev     # choose changes on dev (~45 min on CPU)
#   powershell -ExecutionPolicy Bypass -File scripts\run_m4.ps1 -Phase test    # formal held-out run (~3-4 h on CPU)
# Commit before each phase so git_commit / code_sha in every run record point at the code that produced it.
param([ValidateSet("dev", "test")][string]$Phase = "dev",
      [string]$Conditions = "")
$ErrorActionPreference = "Stop"
Set-Location (Split-Path $PSScriptRoot -Parent)
. .\.venv\Scripts\Activate.ps1
function Run($cmd) { Write-Host "`n> $cmd" -ForegroundColor Cyan; Invoke-Expression $cmd; if ($LASTEXITCODE) { throw "failed: $cmd" } }

if (git status --porcelain -- src configs prompts) { Write-Warning "src/configs/prompts have uncommitted changes: runs will record git_dirty=true" }
Run "python -m pytest -q tests"
Run "python -m src.eval_validate"

if ($Phase -eq "dev") {
  if (-not $Conditions) { $Conditions = "A,A:answer_v2,H:answer_v2" }
  Run "python -m src.retrieval_eval --split dev"
  Run "python -m src.run_eval --split dev --conditions $Conditions --tag m4-dev"
  $run = (Get-ChildItem results\eval -Directory | Where-Object Name -like "*-dev-*" | Sort-Object Name | Select-Object -Last 1).Name
  Run "python -m src.compare results/eval/$run --baseline A --out results/compare/m4-dev"
} else {
  if (-not $Conditions) { $Conditions = "A,A:answer_v2,H:answer_v2,0" }
  Run "python -m src.retrieval_eval --split test --final"
  Run "python -m src.run_eval --split test --final --conditions $Conditions --tag m4-test"
  $run = (Get-ChildItem results\eval -Directory | Where-Object Name -like "*-test-*" | Sort-Object Name | Select-Object -Last 1).Name
  Run "python -m src.compare results/eval/$run --baseline A --out results/compare/m4-test"
  Run "python -m src.threshold_sweep results/eval/$run --condition A"
}
python scripts/hw_probe.py
