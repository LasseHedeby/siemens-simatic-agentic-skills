#!/usr/bin/env bash
set -euo pipefail

# Installs the optional 'simatic-tia-mcp' companion plugin into
# ~/.gemini/config/plugins/simatic-tia-mcp/ for either:
#   --mode http   (Linux/macOS connecting to a Windows TIA host running Streamable HTTP proxy)
#   --mode stdio  (WSL2 invoking Windows TiaMcpServer.exe directly over Stdio)

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SRC_DIR="${REPO_ROOT}/plugins/simatic-tia-mcp"
DEST_DIR="${HOME}/.gemini/config/plugins/simatic-tia-mcp"

MODE=""
URL="http://127.0.0.1:8787/mcp"
EXE_PATH=""
TIA_VERSION="21"
PROJECT_PATH=""
SOFTWARE_PATH=""
EXPORT_PATH=""
ALLOW_WRITE="false"
KEEP_STRUCTURE="false"
WITH_DEPS="false"
ENABLE_ON_INSTALL="false"

usage() {
  cat <<'EOF'
Usage:
  ./scripts/install-tia-mcp-plugin.sh --mode http --url http://<windows-host>:8787/mcp [--enable]
  ./scripts/install-tia-mcp-plugin.sh --mode stdio --exe /mnt/c/Tools/tiaportal-mcp/TiaMcpServer.exe \
      [--tia-version 21] [--project-path 'D:\Plant\Plant.ap21'] [--software-path 'PLC_1'] \
      [--export-path 'D:\Plant\export'] [--keep-structure] [--with-dependencies] [--allow-write] [--enable]

Options:
  --mode <http|stdio>    Required. Transport mode for heilingbrunner/tiaportal-mcp.
  --url <url>            Streamable HTTP endpoint for --mode http (default: http://127.0.0.1:8787/mcp).
  --exe <path>           Path to TiaMcpServer.exe for --mode stdio (e.g., WSL2 interop path).
  --tia-version <n>      TIA Portal major version (default: 21; stdio mode).
  --project-path <path>  Optional binding preset for TIA project file (stdio mode).
  --software-path <path> Optional binding preset for PLC software path (stdio mode).
  --export-path <path>   Optional binding preset for export/import directory (stdio mode).
  --keep-structure       Preset --keep-structure flag (stdio mode).
  --with-dependencies    Preset --with-dependencies flag (stdio mode).
  --allow-write          Register mutating TIA Openness tools (default: read-only; stdio mode).
  --enable               Install with disabled=false in plugin.json (default ships disabled=true).
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --mode) MODE="$2"; shift 2 ;;
    --url) URL="$2"; shift 2 ;;
    --exe) EXE_PATH="$2"; shift 2 ;;
    --tia-version) TIA_VERSION="$2"; shift 2 ;;
    --project-path) PROJECT_PATH="$2"; shift 2 ;;
    --software-path) SOFTWARE_PATH="$2"; shift 2 ;;
    --export-path) EXPORT_PATH="$2"; shift 2 ;;
    --allow-write) ALLOW_WRITE="true"; shift ;;
    --keep-structure) KEEP_STRUCTURE="true"; shift ;;
    --with-dependencies) WITH_DEPS="true"; shift ;;
    --enable) ENABLE_ON_INSTALL="true"; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Unknown argument: $1" >&2; usage; exit 1 ;;
  esac
done

if [[ "${MODE}" != "http" && "${MODE}" != "stdio" ]]; then
  echo "Error: --mode must be 'http' or 'stdio'." >&2
  usage
  exit 1
fi

if [[ "${MODE}" == "stdio" && -z "${EXE_PATH}" ]]; then
  echo "Error: --exe <path-to-TiaMcpServer.exe> is required for --mode stdio." >&2
  exit 1
fi

mkdir -p "${DEST_DIR}/rules" "${DEST_DIR}/skills"
cp "${SRC_DIR}/README.md" "${DEST_DIR}/README.md"
cp -r "${SRC_DIR}/rules/." "${DEST_DIR}/rules/"
cp -r "${SRC_DIR}/skills/." "${DEST_DIR}/skills/"

python3 - "${SRC_DIR}/plugin.json" "${DEST_DIR}/plugin.json" "${DEST_DIR}/mcp_config.json" \
  "${MODE}" "${URL}" "${EXE_PATH}" "${TIA_VERSION}" "${PROJECT_PATH}" "${SOFTWARE_PATH}" \
  "${EXPORT_PATH}" "${ALLOW_WRITE}" "${KEEP_STRUCTURE}" "${WITH_DEPS}" "${ENABLE_ON_INSTALL}" <<'EOF'
import json, pathlib, sys

(
    src_manifest, dst_manifest, dst_mcp,
    mode, url, exe_path, tia_ver, proj, sw, exp,
    allow_write, keep_struct, with_deps, enable_on_install
) = sys.argv[1:]

manifest = json.loads(pathlib.Path(src_manifest).read_text(encoding="utf-8"))
if enable_on_install == "true":
    manifest.pop("disabled", None)
else:
    manifest["disabled"] = True
pathlib.Path(dst_manifest).write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

if mode == "http":
    mcp = {
        "mcpServers": {
            "simatic-tiaportal": {
                "url": url
            }
        }
    }
else:
    args = ["--tia-major-version", tia_ver, "--logging", "1"]
    if proj:
        args += ["--project-path", proj]
    if sw:
        args += ["--software-path", sw]
    if exp:
        args += ["--export-path", exp]
    if keep_struct == "true":
        args.append("--keep-structure")
    if with_deps == "true":
        args.append("--with-dependencies")
    if allow_write == "true":
        args.append("--allow-write")
    mcp = {
        "mcpServers": {
            "simatic-tiaportal": {
                "command": exe_path,
                "args": args
            }
        }
    }

pathlib.Path(dst_mcp).write_text(json.dumps(mcp, indent=2) + "\n", encoding="utf-8")
EOF

echo "Installed optional companion plugin to: ${DEST_DIR} (mode=${MODE})"
if [[ "${ENABLE_ON_INSTALL}" != "true" ]]; then
  echo "Plugin installed disabled by default. Enable 'SIMATIC TIA Portal MCP' in Antigravity Customizations -> Plugins when ready."
fi
