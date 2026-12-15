#!/usr/bin/env bash
set -euo pipefail

script_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
repo_root=$(cd -- "$script_dir/../../../.." && pwd -P)
source_dir="$repo_root/apps/Simulation/docs/changes"
postfreeze_builder="$source_dir/20261021-postfreeze-summary-review/build_postfreeze_review.mjs"
v2_builder="$source_dir/20261021-report-workbook-supplement/build_report_workbook.mjs"
v3_builder="$source_dir/20261021-report-workbook-supplement/build_report_workbook_v3.mjs"
default_output="$repo_root/apps/Simulation/recordings/stereo_v1_1/paper1_v1_2_001/outputs/20261021-postfreeze-summary-review/stereo_v1_2_summary_report_ready_v3.xlsx"
output_path="$default_output"
force=0

usage() {
  cat <<'USAGE'
Usage:
  build_report_ready_v3.sh [--output PATH] [--force]

Rebuilds the report-ready V3 workbook from the existing v1.2 summary and frozen
analysis. Intermediate workbooks are kept in a temporary directory and removed.

Options:
  --output PATH  Destination .xlsx path. Relative paths are resolved from SASL root.
  --force        Replace the destination if it already exists.
USAGE
}

while (($#)); do
  case "$1" in
    --output)
      (($# >= 2)) || { usage >&2; exit 2; }
      output_path="$2"
      shift 2
      ;;
    --force)
      force=1
      shift
      ;;
    --help|-h)
      usage
      exit 0
      ;;
    *)
      usage >&2
      exit 2
      ;;
  esac
done

if [[ "$output_path" != /* ]]; then
  output_path="$repo_root/$output_path"
fi
output_dir=$(dirname -- "$output_path")
mkdir -p -- "$output_dir"
output_path=$(realpath -m -- "$output_path")

if [[ -e "$output_path" && "$force" -ne 1 ]]; then
  printf 'Refusing to replace existing workbook: %s\nPass --force to replace it.\n' "$output_path" >&2
  exit 2
fi

for source_file in "$postfreeze_builder" "$v2_builder" "$v3_builder"; do
  if [[ ! -f "$source_file" ]]; then
    printf 'Workbook builder source is missing: %s\n' "$source_file" >&2
    exit 2
  fi
done

primary_node_modules=${CODEX_PRIMARY_NODE_MODULES:-${HOME}/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules}
if [[ ! -d "$primary_node_modules/@oai/artifact-tool" ]]; then
  printf 'Codex spreadsheet runtime not found at %s\n' "$primary_node_modules" >&2
  printf 'Set CODEX_PRIMARY_NODE_MODULES to its node_modules directory.\n' >&2
  exit 2
fi

tmp_dir=$(mktemp -d "$output_dir/.report-v3-build.XXXXXX")
cleanup() {
  rm -rf -- "$tmp_dir"
}
trap cleanup EXIT

ln -s -- "$primary_node_modules" "$tmp_dir/node_modules"
cp -- "$postfreeze_builder" "$tmp_dir/build_postfreeze_review.mjs"
cp -- "$v2_builder" "$tmp_dir/build_report_workbook.mjs"
cp -- "$v3_builder" "$tmp_dir/build_report_workbook_v3.mjs"
mkdir -p -- "$tmp_dir/postfreeze" "$tmp_dir/v2" "$tmp_dir/v3"

cd -- "$repo_root"
SASL_REPORT_WORKBOOK_OUTPUT_DIR="$tmp_dir/postfreeze" \
  node "$tmp_dir/build_postfreeze_review.mjs"
SASL_REPORT_WORKBOOK_INPUT_PATH="$tmp_dir/postfreeze/stereo_v1_2_summary_postfreeze_reviewed.xlsx" \
SASL_REPORT_WORKBOOK_OUTPUT_DIR="$tmp_dir/v2" \
  node "$tmp_dir/build_report_workbook.mjs"
SASL_REPORT_WORKBOOK_INPUT_PATH="$tmp_dir/v2/stereo_v1_2_summary_report_ready_v2.xlsx" \
SASL_REPORT_WORKBOOK_OUTPUT_DIR="$tmp_dir/v3" \
  node "$tmp_dir/build_report_workbook_v3.mjs"

generated="$tmp_dir/v3/stereo_v1_2_summary_report_ready_v3.xlsx"
if [[ ! -s "$generated" ]]; then
  printf 'V3 workbook was not produced.\n' >&2
  exit 1
fi
mv -f -- "$generated" "$output_path"
printf 'V3 workbook: %s\n' "$output_path"
