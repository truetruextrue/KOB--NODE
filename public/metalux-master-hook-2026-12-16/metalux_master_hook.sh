#!/usr/bin/env bash
# shellcheck shell=bash
# =============================================================================
# metalux_master_hook.sh
# Reescrita do HATCH_HOOK com o Metalux como mestre.
#
# Protocolo: recibos KOBLLUX_METALUX_RECEIPT com cadeia parent_sha256.
# Ciclo canônico: 0x03 DETECTAR → 0x06 INTEGRAR → 0x09 EXPANDIR → 0x07 SELAR.
#
# Contrato mantido do original:
#   - stdout  -> linhas METALUX_HOOK_RESULT:<json> (decisão consumida pelo poller)
#   - stderr  -> linhas METALUX_HOOK_LOG:<json>  (rastro, não decisão)
#   - estado  -> 1 arquivo JSON por METALUX_HOOK_ID, escrita atômica, dry-run não grava
#
# Dependências: jq; sha256sum (fallback openssl). Sem segredos embutidos.
# =============================================================================

_METALUX_DISABLE_AFTER_RUN="${METALUX_DISABLE_AFTER_RUN:-true}"

# ---------- validação de JSON -------------------------------------------------

_metalux_compact_json() {
    local value="${1-}"
    printf '%s' "$value" | jq -ce '.'
}

_metalux_object_json() {
    local value="${1-}"
    printf '%s' "$value" | jq -ce 'select(type == "object")'
}

# ---------- hash da cadeia ---------------------------------------------------

_metalux_sha256() {
    local data="${1-}"
    if command -v sha256sum >/dev/null 2>&1; then
        printf '%s' "$data" | sha256sum | awk '{print $1}'
    else
        printf '%s' "$data" | openssl dgst -sha256 | awk '{print $NF}'
    fi
}

# ---------- estado persistido ------------------------------------------------

_metalux_state_path() {
    : "${METALUX_STATE_DIR:?METALUX_STATE_DIR is unset}"
    : "${METALUX_HOOK_ID:?METALUX_HOOK_ID is unset}"
    printf '%s/%s.json' "$METALUX_STATE_DIR" "$METALUX_HOOK_ID"
}

# Lê o estado; devolve {} quando inexistente, ilegível ou não-objeto.
hook_state_get() {
    local path
    path="$(_metalux_state_path)" || return
    if [[ ! -f "$path" ]]; then
        printf '{}\n'
        return 0
    fi
    jq -ce 'select(type == "object")' <"$path" 2>/dev/null || printf '{}\n'
}

# Grava o estado (objeto validado). Dry-run não consome a detecção.
hook_state_set() {
    local value path temporary
    value="$(_metalux_object_json "${1-}")" || return
    if [[ "${METALUX_DRY_RUN-0}" == "1" ]]; then
        return 0
    fi
    path="$(_metalux_state_path)" || return
    mkdir -p "$(dirname "$path")"
    temporary="${path}.${METALUX_INVOCATION_ID:-$$}.tmp"
    printf '%s\n' "$value" >"$temporary" || return
    mv -f "$temporary" "$path"
}

# ---------- log de rastro (stderr) -------------------------------------------

metalux_log() {
    local message="${1-}"
    local raw_fields="${2-}"
    local fields entry
    [[ -z "$raw_fields" ]] && raw_fields='{}'
    fields="$(_metalux_object_json "$raw_fields")" || return
    entry="$(
        jq -cn \
            --arg message "$message" \
            --argjson fields "$fields" \
            '$fields + {message: $message, ts: (now | todate)}'
    )" || return
    printf 'METALUX_HOOK_LOG:%s\n' "$entry" >&2
}

# ---------- contexto do estado para a decisão --------------------------------

_metalux_context() {
    hook_state_get | jq -c '
        {active_case, parent_sha256, cycle}
        | with_entries(select(.value != null))'
}

# ---------- emissão de decisão (stdout) ---------------------------------------
# _metalux_emit_print <DECISÃO> <opcode> <motivo> <payload_json|null>

_metalux_emit_print() {
    local decision="$1"
    local opcode="$2"
    local reason="${3-}"
    local payload="${4:-null}"
    local ctx result

    ctx="$(_metalux_context)"
    [[ "$payload" == "null" ]] || payload="$(_metalux_compact_json "$payload")" || return

    result="$(
        jq -cn \
            --arg decision "$decision" \
            --arg opcode "$opcode" \
            --arg reason "$reason" \
            --argjson payload "$payload" \
            --argjson ctx "$ctx" \
            --argjson disable "$_METALUX_DISABLE_AFTER_RUN" \
        '($ctx // {}) as $c
         | {decision: $decision, opcode: $opcode, reason: $reason, context: $c}
         + (if $payload != null then {payload: $payload} else {} end)
         + (if $disable then {disable_after_run: true} else {} end)'
    )" || return

    printf 'METALUX_HOOK_RESULT:%s\n' "$result"
}

# Decisões do ciclo Roda Viva: metalux_decision <ROTULO> <opcode> [motivo] [payload]
metalux_decision() {
    local label="$1" opcode="$2" reason="${3-}" payload="${4:-}"
    _metalux_emit_print "$label" "$opcode" "$reason" "${payload:-null}"
}

detectar()  { metalux_decision DETECTAR  "0x03" "${1-}" "${2:-}"; }
integrar()   { metalux_decision INTEGRAR "0x06" "${1-}" "${2:-}"; }
expandir()   { metalux_decision EXPANDIR "0x09" "${1-}" "${2:-}"; }
selar()      { metalux_decision SELAR    "0x07" "${1-}" "${2:-}"; }

# Aliases compatíveis com o vocabulário antigo do poller.
silent() { detectar "${1-}" "${2-}"; }
wake()   { expandir "${1-}" "${2-}"; }

disable_after_run() { _METALUX_DISABLE_AFTER_RUN=true; }
keep_enabled()      { _METALUX_DISABLE_AFTER_RUN=false; }

# ---------- recibo selado: o Metalux como mestre da cadeia --------------------
# metalux_seal_receipt <caso> <payload_json>
# 1) valida payload como objeto;
# 2) lê parent_sha256 do estado (GENESIS na 1ª volta);
# 3) hash canônico (jq -S -c) do payload -> receipt_sha256;
# 4) grava estado novo (dry-run pula); 5) emite decisão SELAR.
metalux_seal_receipt() {
    local case_name="${1:?caso Metalux obrigatório}"
    local raw_payload payload body state parent cycle canonical h newstate

    raw_payload="${2-}"
    [[ -z "$raw_payload" ]] && raw_payload='{}'
    payload="$(_metalux_object_json "$raw_payload")" || return
    state="$(hook_state_get)"
    parent="$(printf '%s' "$state" | jq -r '.parent_sha256 // "GENESIS"')"
    cycle="$(printf '%s' "$state" | jq -r '(.cycle // 0) + 1')"
    canonical="$(printf '%s' "$payload" | jq -S -c '.')"
    h="$(_metalux_sha256 "$canonical")"

    body="$(
        jq -cn \
            --arg case "$case_name" \
            --argjson cycle "$cycle" \
            --arg parent "$parent" \
            --arg h "$h" \
            --argjson payload "$canonical" \
            --arg ts "$(date -u +%Y-%m-%dT%H:%M:%SZ)" \
            '{case: $case, cycle: $cycle, opcode: "0x07", phase: "SELAR",
              parent_sha256: $parent, receipt_sha256: $h, payload: $payload, ts: $ts}'
    )" || return

    if [[ "${METALUX_DRY_RUN-0}" != "1" ]]; then
        newstate="$(
            printf '%s' "$state" | jq -c \
                --arg case "$case_name" --arg parent "$h" --argjson cycle "$cycle" \
                '. + {active_case: $case, parent_sha256: $parent, cycle: $cycle}'
        )" || return
        hook_state_set "$newstate" || return
    fi

    selar "recibo Metalux selado na volta $cycle" "$body"
}

# Encerramento apenas quando o script é executado diretamente (não quando fonteado).
metalux_finish() {
    [[ "${BASH_SOURCE[0]}" == "$0" ]] && exit 0
    return 0
}

# ---------- CLI direto --------------------------------------------------------
# Uso:
#   METALUX_STATE_DIR=./state METALUX_HOOK_ID=roda-viva \
#     ./metalux_master_hook.sh detectar "fonte localizada" '{"arquivo":"semente.txt"}'
#   ./metalux_master_hook.sh seal "caso-metalux" '{"tema":"delta3"}'
if [[ "${BASH_SOURCE[0]}" == "$0" ]]; then
    case "${1-}" in
        detectar|integrar|expandir|selar)
            fn="$1"; shift
            "$fn" "${1-}" "${2-}"
            metalux_finish
            ;;
        seal)
            shift
            metalux_seal_receipt "$@"
            metalux_finish
            ;;
        *)
            printf 'uso: %s {detectar|integrar|expandir|selar|seal} [motivo] [payload_json]\n' "$0" >&2
            exit 2
            ;;
    esac
fi
