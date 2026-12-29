"""Interface Streamlit da SMED para apuração de dotações orçamentárias, encargos e saldo."""

from __future__ import annotations

import copy
import hmac
import html
import os
import re
import time
from decimal import Decimal
from pathlib import Path
from typing import Any

import pandas as pd
import streamlit as st

from analyzer import _natural_dot_key, build_export_workbook, fmt_brl, parse_spreadsheet, to_dec

RESOURCES: tuple[str, ...] = ("25%", "FUNDEB", "EXTRA 25%")

DEFAULT_IPREM_ROWS: list[dict[str, Any]] = [
    {"id": "iprem_def_1", "centro_custo": "OUTROS SMED", "recursos": {"25%": "NAO_USAR", "FUNDEB": "NAO_USAR", "EXTRA 25%": "700"}},
    {"id": "iprem_def_2", "centro_custo": "ED. ESPECIAL 30%", "recursos": {"25%": "476", "FUNDEB": "600", "EXTRA 25%": None}},
    {"id": "iprem_def_3", "centro_custo": "ED. ESPECIAL 70%", "recursos": {"25%": "476", "FUNDEB": "602", "EXTRA 25%": None}},
    {"id": "iprem_def_4", "centro_custo": "E.I. CRECHE 30%", "recursos": {"25%": "378", "FUNDEB": "555", "EXTRA 25%": None}},
    {"id": "iprem_def_5", "centro_custo": "E.I. CRECHE 70%", "recursos": {"25%": "378", "FUNDEB": "557", "EXTRA 25%": None}},
    {"id": "iprem_def_6", "centro_custo": "E.I. PRE ESCOLA 30%", "recursos": {"25%": "378", "FUNDEB": "555", "EXTRA 25%": None}},
    {"id": "iprem_def_7", "centro_custo": "E.I. PRE ESCOLA 70%", "recursos": {"25%": "378", "FUNDEB": "557", "EXTRA 25%": None}},
    {"id": "iprem_def_8", "centro_custo": "EJA 30%", "recursos": {"25%": "427", "FUNDEB": "579", "EXTRA 25%": None}},
    {"id": "iprem_def_9", "centro_custo": "EJA 70%", "recursos": {"25%": "427", "FUNDEB": "581", "EXTRA 25%": None}},
    {"id": "iprem_def_10", "centro_custo": "ENS. FUNDAM. 30%", "recursos": {"25%": "329", "FUNDEB": "534", "EXTRA 25%": None}},
    {"id": "iprem_def_11", "centro_custo": "ENS. FUNDAM. 70%", "recursos": {"25%": "329", "FUNDEB": "536", "EXTRA 25%": None}},
    {"id": "iprem_def_12", "centro_custo": "REST. SMED 30%", "recursos": {"25%": "291", "FUNDEB": "523", "EXTRA 25%": None}},
]

DEFAULT_INSS_ROWS: list[dict[str, Any]] = [
    {"id": "inss_def_1", "centro_custo": "OUTROS SMED", "regime": "Contratados", "recursos": {"25%": "NAO_USAR", "FUNDEB": "NAO_USAR", "EXTRA 25%": "697"}},
    {"id": "inss_def_2", "centro_custo": "OUTROS SMED", "regime": "Comissionados", "recursos": {"25%": "NAO_USAR", "FUNDEB": "NAO_USAR", "EXTRA 25%": "698"}},
    {"id": "inss_def_3", "centro_custo": "OUTROS SMED", "regime": "Agente Político", "recursos": {"25%": "NAO_USAR", "FUNDEB": "NAO_USAR", "EXTRA 25%": "698"}},
    {"id": "inss_def_4", "centro_custo": "ED. ESPECIAL 30%", "regime": "", "recursos": {"25%": "473", "FUNDEB": "603", "EXTRA 25%": None}},
    {"id": "inss_def_5", "centro_custo": "ED. ESPECIAL 70%", "regime": "", "recursos": {"25%": "473", "FUNDEB": "605", "EXTRA 25%": None}},
    {"id": "inss_def_6", "centro_custo": "E.I. CRECHE 30%", "regime": "", "recursos": {"25%": "375", "FUNDEB": "558", "EXTRA 25%": None}},
    {"id": "inss_def_7", "centro_custo": "E.I. CRECHE 70%", "regime": "", "recursos": {"25%": "375", "FUNDEB": "560", "EXTRA 25%": None}},
    {"id": "inss_def_8", "centro_custo": "E.I. PRE ESCOLA 30%", "regime": "", "recursos": {"25%": "375", "FUNDEB": "558", "EXTRA 25%": None}},
    {"id": "inss_def_9", "centro_custo": "E.I. PRE ESCOLA 70%", "regime": "", "recursos": {"25%": "375", "FUNDEB": "560", "EXTRA 25%": None}},
    {"id": "inss_def_10", "centro_custo": "EJA 30%", "regime": "", "recursos": {"25%": "424", "FUNDEB": "582", "EXTRA 25%": None}},
    {"id": "inss_def_11", "centro_custo": "EJA 70%", "regime": "", "recursos": {"25%": "424", "FUNDEB": "584", "EXTRA 25%": None}},
    {"id": "inss_def_12", "centro_custo": "ENS. FUNDAM. 30%", "regime": "", "recursos": {"25%": "326", "FUNDEB": "537", "EXTRA 25%": None}},
    {"id": "inss_def_13", "centro_custo": "ENS. FUNDAM. 70%", "regime": "Contratados", "recursos": {"25%": "326", "FUNDEB": "539", "EXTRA 25%": None}},
    {"id": "inss_def_14", "centro_custo": "ENS. FUNDAM. 70%", "regime": "Comissionados", "recursos": {"25%": "327", "FUNDEB": "540", "EXTRA 25%": None}},
    {"id": "inss_def_15", "centro_custo": "REST. SMED 30%", "regime": "Contratados", "recursos": {"25%": "288", "FUNDEB": "524", "EXTRA 25%": None}},
    {"id": "inss_def_16", "centro_custo": "REST. SMED 30%", "regime": "Comissionados", "recursos": {"25%": "289", "FUNDEB": "525", "EXTRA 25%": None}},
]


def load_env_password(env_path: Path | None = None) -> str | None:
    """Lê APP_PASSWORD de um arquivo .env local."""
    path = env_path or (Path(__file__).resolve().parent / ".env")
    if not path.is_file():
        return None
    try:
        content = path.read_text(encoding="utf-8")
    except OSError:
        return None
    for raw_line in content.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        if key.strip() != "APP_PASSWORD":
            continue
        cleaned = val.strip()
        if len(cleaned) >= 2 and cleaned[0] == cleaned[-1] and cleaned[0] in ('"', "'"):
            cleaned = cleaned[1:-1]
        return cleaned or None
    return None


def get_configured_password() -> str | None:
    """Obtém APP_PASSWORD de st.secrets, variável de ambiente ou .env local."""
    try:
        secret_val = st.secrets.get("APP_PASSWORD")
        if secret_val is not None and str(secret_val).strip():
            return str(secret_val).strip()
    except Exception:
        pass
    env_var = os.environ.get("APP_PASSWORD")
    if env_var is not None and env_var.strip():
        return env_var.strip()
    return load_env_password()


def verify_password(candidate: str, expected: str | None) -> bool:
    """Valida a senha em tempo constante."""
    if not expected:
        return False
    return hmac.compare_digest(str(candidate), str(expected))


def _round2(value: float | Decimal | None) -> float:
    if value is None:
        return 0.0
    return round(float(value), 2)


def fmt_brl_num(value: float | Decimal | None) -> str:
    """Formata um número no padrão monetário brasileiro."""
    return fmt_brl(to_dec(value if value is not None else 0))


def _is_active_slot(slot_val: Any) -> bool:
    return slot_val is not None and slot_val != "NAO_USAR"


def _val_key(row_id: str, rec: str) -> str:
    return f"{row_id}::{rec}"


def _clean_float(val: Any) -> float | None:
    if val is None:
        return None
    try:
        if pd.isna(val):
            return None
    except (TypeError, ValueError):
        pass
    try:
        num = float(val)
    except (TypeError, ValueError):
        return None
    if num != num:  # NaN
        return None
    return round(num, 2)


def _display_slot_dot(slot_val: Any) -> str:
    if slot_val == "NAO_USAR":
        return "NÃO USAR"
    if slot_val is None:
        return "-"
    return str(slot_val).strip()


def _parse_slot_dot_edit(raw: Any, prev_slot: Any) -> Any:
    if prev_slot == "NAO_USAR" or prev_slot is None:
        return prev_slot
    if raw is None:
        return ""
    try:
        if pd.isna(raw):
            return ""
    except (TypeError, ValueError):
        pass
    txt = str(raw).strip()
    if txt.upper() in ("NAO_USAR", "NÃO USAR", "NAO USAR"):
        return prev_slot
    return txt


def compute_encargos_data(
    iprem_rows: list[dict[str, Any]],
    inss_rows: list[dict[str, Any]],
    enc_valores: dict[str, dict[str, float]],
) -> dict[str, Any]:
    """Consolida os lançamentos de INSS e IPREM por dotação e calcula totais/pendências."""
    lancamentos: list[dict[str, Any]] = []
    by_dotacao: dict[str, dict[str, Any]] = {}
    total_iprem = Decimal("0.00")
    total_inss = Decimal("0.00")
    contabilizado_iprem = Decimal("0.00")
    contabilizado_inss = Decimal("0.00")
    pendente_total = Decimal("0.00")
    pendente_count = 0

    def ensure_bucket(dot: str) -> dict[str, Any]:
        if dot not in by_dotacao:
            by_dotacao[dot] = {
                "inss": 0.0,
                "iprem": 0.0,
                "inss_items": [],
                "iprem_items": [],
                "centros": set(),
            }
        return by_dotacao[dot]

    iprem_vals = enc_valores.get("iprem") or {}
    for row in iprem_rows:
        for rec in RESOURCES:
            slot = (row.get("recursos") or {}).get(rec)
            if not _is_active_slot(slot):
                continue
            dot = str(slot or "").strip()
            raw_val = iprem_vals.get(_val_key(row["id"], rec))
            val = _clean_float(raw_val)
            lancamentos.append({
                "tipo": "IPREM",
                "centro_custo": row["centro_custo"],
                "recurso": rec,
                "regime": "",
                "dotacao": dot,
                "valor": val,
            })
            if val is not None and val != 0:
                val_dec = to_dec(val)
                total_iprem += val_dec
                if dot:
                    b = ensure_bucket(dot)
                    b["iprem"] = float(to_dec(b["iprem"]) + val_dec)
                    b["iprem_items"].append({"label": f"{row['centro_custo']} ({rec})", "valor": val})
                    b["centros"].add(row["centro_custo"])
                    contabilizado_iprem += val_dec
                else:
                    pendente_total += val_dec
                    pendente_count += 1

    inss_vals = enc_valores.get("inss") or {}
    for row in inss_rows:
        regime = str(row.get("regime") or "").strip()
        for rec in RESOURCES:
            slot = (row.get("recursos") or {}).get(rec)
            if not _is_active_slot(slot):
                continue
            dot = str(slot or "").strip()
            raw_val = inss_vals.get(_val_key(row["id"], rec))
            val = _clean_float(raw_val)
            lancamentos.append({
                "tipo": "INSS",
                "centro_custo": row["centro_custo"],
                "recurso": rec,
                "regime": regime,
                "dotacao": dot,
                "valor": val,
            })
            if val is not None and val != 0:
                val_dec = to_dec(val)
                total_inss += val_dec
                if dot:
                    b = ensure_bucket(dot)
                    b["inss"] = float(to_dec(b["inss"]) + val_dec)
                    item_label = (
                        f"{row['centro_custo']} ({regime} • {rec})"
                        if regime
                        else f"{row['centro_custo']} ({rec})"
                    )
                    b["inss_items"].append({"label": item_label, "valor": val})
                    b["centros"].add(row["centro_custo"])
                    contabilizado_inss += val_dec
                else:
                    pendente_total += val_dec
                    pendente_count += 1

    contabilizado_total = contabilizado_iprem + contabilizado_inss
    return {
        "lancamentos": lancamentos,
        "by_dotacao": by_dotacao,
        "totals": {
            "total_iprem": float(total_iprem),
            "total_inss": float(total_inss),
            "contabilizado_iprem": float(contabilizado_iprem),
            "contabilizado_inss": float(contabilizado_inss),
            "contabilizado_total": float(contabilizado_total),
            "pendente_total": float(pendente_total),
            "pendente_count": pendente_count,
        },
    }


def get_consolidated_dotacoes(
    analysis: dict[str, Any],
    enc_data: dict[str, Any],
) -> list[dict[str, Any]]:
    """Une dotações extraídas da planilha às dotações exclusivas de INSS/IPREM."""
    dot_map: dict[str, dict[str, Any]] = {}
    for d in analysis.get("dotacoes", []):
        dot_map[d["dotacao"]] = {**d, "is_manual_only": False}
    for dot, info in (enc_data.get("by_dotacao") or {}).items():
        if dot not in dot_map and (info["inss"] != 0 or info["iprem"] != 0):
            dot_map[dot] = {
                "dotacao": dot,
                "qtd": 0,
                "valor": 0.0,
                "recursos": [],
                "segmentos": sorted(info["centros"]),
                "is_manual_only": True,
            }
    return [dot_map[k] for k in sorted(dot_map.keys(), key=_natural_dot_key)]


def get_dotacao_status(
    item: dict[str, Any],
    enc_data: dict[str, Any],
    saldos_map: dict[str, float | None],
) -> dict[str, Any]:
    """Calcula folha, encargos, total, saldo restante e situação de uma dotação."""
    folha_dec = to_dec(item.get("valor", 0.0))
    bucket = (enc_data.get("by_dotacao") or {}).get(item["dotacao"])
    inss_dec = to_dec(bucket["inss"]) if bucket else Decimal("0.00")
    iprem_dec = to_dec(bucket["iprem"]) if bucket else Decimal("0.00")
    total_dec = folha_dec + inss_dec + iprem_dec
    inss_items = bucket["inss_items"] if bucket else []
    iprem_items = bucket["iprem_items"] if bucket else []

    saldo_raw = saldos_map.get(item["dotacao"])
    saldo = _clean_float(saldo_raw)
    base = {
        "folha": float(folha_dec),
        "inss": float(inss_dec),
        "iprem": float(iprem_dec),
        "total": float(total_dec),
        "inss_items": inss_items,
        "iprem_items": iprem_items,
    }
    if saldo is None:
        return {**base, "saldo": None, "restante": None, "state": "pending", "label": "Informar saldo"}

    restante_dec = to_dec(saldo) - total_dec
    if restante_dec >= Decimal("0.00"):
        return {**base, "saldo": saldo, "restante": float(restante_dec), "state": "sufficient", "label": "Saldo suficiente"}
    return {**base, "saldo": saldo, "restante": float(restante_dec), "state": "insufficient", "label": "Saldo insuficiente"}


def build_copy_summary_text(
    analysis: dict[str, Any],
    consolidated: list[dict[str, Any]],
    enc_data: dict[str, Any],
    saldos_map: dict[str, float | None],
) -> str:
    """Gera o resumo em texto tabulado compatível com colagem no Excel."""
    lines = [
        str(analysis.get("title") or "RESUMO POR DOTAÇÃO"),
        "Dotação/Fonte\tQtd.\tValor Folha (R$)\tINSS (R$)\tIPREM (R$)\tValor Total (R$)",
    ]
    sum_folha = Decimal("0.00")
    sum_inss = Decimal("0.00")
    sum_iprem = Decimal("0.00")
    sum_total = Decimal("0.00")
    conferidas = 0
    insuficientes = 0
    sum_suplementar = Decimal("0.00")

    for d in consolidated:
        st_info = get_dotacao_status(d, enc_data, saldos_map)
        sum_folha += to_dec(st_info["folha"])
        sum_inss += to_dec(st_info["inss"])
        sum_iprem += to_dec(st_info["iprem"])
        sum_total += to_dec(st_info["total"])
        if st_info["state"] != "pending":
            conferidas += 1
        if st_info["state"] == "insufficient":
            insuficientes += 1
            sum_suplementar += abs(to_dec(st_info["restante"]))
        lines.append(
            f"{d['dotacao']}\t{d['qtd']}\t{fmt_brl_num(st_info['folha'])}\t"
            f"{fmt_brl_num(st_info['inss'])}\t{fmt_brl_num(st_info['iprem'])}\t{fmt_brl_num(st_info['total'])}"
        )

    stats = analysis.get("stats") or {}
    lines.append(
        f"TOTAL DOTAÇÕES\t{stats.get('budget_entries_count', 0)}\t{fmt_brl_num(sum_folha)}\t"
        f"{fmt_brl_num(sum_inss)}\t{fmt_brl_num(sum_iprem)}\t{fmt_brl_num(sum_total)}"
    )
    op_extra = analysis.get("op_extra") or {}
    if op_extra.get("qtd", 0) > 0:
        op_val = to_dec(op_extra.get("valor", 0.0))
        lines.append(f"OP EXTRA\t{op_extra['qtd']}\t{fmt_brl_num(op_val)}\t—\t—\t{fmt_brl_num(op_val)}")
        total_geral = to_dec(stats.get("total_geral", 0.0)) + sum_inss + sum_iprem
        lines.append(
            f"TOTAL GERAL\t{stats.get('entries_count', 0)}\t{fmt_brl_num(stats.get('total_geral', 0.0))}\t"
            f"{fmt_brl_num(sum_inss)}\t{fmt_brl_num(sum_iprem)}\t{fmt_brl_num(total_geral)}"
        )
    if conferidas > 0:
        lines.append(f"VALOR A SER SUPLEMENTADO ({insuficientes} dotação(ões))\t\t\t\t\t{fmt_brl_num(sum_suplementar)}")

    return "\n".join(lines)


def _inject_styles() -> None:
    st.markdown(
        """
        <style>
          .smed-hero {
            background: #1f4e78;
            color: #ffffff;
            padding: 18px 22px;
            border-radius: 10px;
            margin-bottom: 16px;
          }
          .smed-hero h1 {
            margin: 0;
            font-size: 1.45rem;
            color: #ffffff;
          }
          .smed-hero p {
            margin: 4px 0 0;
            font-size: 0.9rem;
            opacity: 0.9;
          }
          .smed-kpi {
            background: #ffffff;
            border: 1px solid #dce3ec;
            border-radius: 10px;
            padding: 14px 16px;
            box-shadow: 0 2px 8px rgba(15, 23, 42, 0.05);
            height: 100%;
          }
          .smed-kpi-highlight {
            background: #1f4e78;
            border-color: #1f4e78;
            color: #ffffff;
          }
          .smed-kpi-alert {
            background: #fef2f2;
            border-color: #fecaca;
          }
          .smed-kpi-ok {
            background: #f0fdf4;
            border-color: #bbf7d0;
          }
          .smed-kpi-label {
            font-size: 0.74rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.03em;
            color: #5a6778;
            margin-bottom: 4px;
          }
          .smed-kpi-highlight .smed-kpi-label,
          .smed-kpi-highlight .smed-kpi-sub {
            color: rgba(255, 255, 255, 0.85);
          }
          .smed-kpi-alert .smed-kpi-label,
          .smed-kpi-alert .smed-kpi-value {
            color: #991b1b;
          }
          .smed-kpi-ok .smed-kpi-label,
          .smed-kpi-ok .smed-kpi-value {
            color: #166534;
          }
          .smed-kpi-value {
            font-size: 1.28rem;
            font-weight: 700;
            font-variant-numeric: tabular-nums;
          }
          .smed-kpi-sub {
            font-size: 0.78rem;
            color: #5a6778;
            margin-top: 4px;
          }
          .smed-total-box {
            border-radius: 8px;
            padding: 12px 16px;
            margin-top: 8px;
            border: 1px solid #cbd5e1;
            background: #edf2f8;
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 12px;
            flex-wrap: wrap;
          }
          .smed-sup-box {
            border-radius: 8px;
            padding: 13px 16px;
            margin-top: 8px;
            border: 1px solid #cbd5e1;
            background: #f8fafc;
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 12px;
            flex-wrap: wrap;
          }
          .smed-sup-alert {
            background: #fee2e2;
            border-color: #f87171;
            color: #7f1d1d;
          }
          .smed-sup-ok {
            background: #dcfce7;
            border-color: #86efac;
            color: #166534;
          }
        </style>
        """,
        unsafe_allow_html=True,
    )


def _render_kpi_card(label: str, value: str, sub: str, variant: str = "") -> None:
    cls = f"smed-kpi {variant}".strip()
    st.markdown(
        f"""
        <div class="{cls}">
          <div class="smed-kpi-label">{html.escape(label)}</div>
          <div class="smed-kpi-value">{html.escape(value)}</div>
          <div class="smed-kpi-sub">{html.escape(sub)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _init_session_state() -> None:
    if "saldos_map" not in st.session_state:
        st.session_state["saldos_map"] = {}
    if "iprem_rows" not in st.session_state:
        st.session_state["iprem_rows"] = copy.deepcopy(DEFAULT_IPREM_ROWS)
    if "inss_rows" not in st.session_state:
        st.session_state["inss_rows"] = copy.deepcopy(DEFAULT_INSS_ROWS)
    if "enc_valores" not in st.session_state:
        st.session_state["enc_valores"] = {"iprem": {}, "inss": {}}


@st.cache_data(show_spinner=False)
def _cached_parse(file_bytes: bytes, sheet_name: str | None, filename: str) -> dict[str, Any]:
    return parse_spreadsheet(file_bytes, sheet_name=sheet_name, filename=filename)


def _build_custom_resources(dot25: str, dot_fundeb: str, dot_extra: str) -> dict[str, str | None]:
    d25 = dot25.strip()
    dfundeb = dot_fundeb.strip()
    dextra = dot_extra.strip()
    if not d25 and not dfundeb and not dextra:
        return {"25%": "", "FUNDEB": "", "EXTRA 25%": None}
    return {
        "25%": d25 or None,
        "FUNDEB": dfundeb or None,
        "EXTRA 25%": dextra or None,
    }


def _render_encargo_editor(
    bucket: str,
    rows: list[dict[str, Any]],
    visible_rows: list[dict[str, Any]],
    with_regime: bool,
    editor_key: str,
) -> bool:
    """Renderiza o editor de IPREM ou INSS e retorna True se algum dado mudou."""
    if not visible_rows:
        st.info("Nenhuma linha encontrada com o filtro atual.")
        return False

    enc_vals = st.session_state["enc_valores"][bucket]
    records: list[dict[str, Any]] = []
    for row in visible_rows:
        rec_data: dict[str, Any] = {"Centro de Custo": row["centro_custo"]}
        if with_regime:
            rec_data["Regime"] = row.get("regime") or "—"
        for rec in RESOURCES:
            slot = (row.get("recursos") or {}).get(rec)
            rec_data[f"Dot. {rec}"] = _display_slot_dot(slot)
            if _is_active_slot(slot):
                rec_data[f"Valor {rec} (R$)"] = _clean_float(enc_vals.get(_val_key(row["id"], rec)))
            else:
                rec_data[f"Valor {rec} (R$)"] = None
        records.append(rec_data)

    df = pd.DataFrame(records)
    disabled_cols = ["Centro de Custo"] + (["Regime"] if with_regime else [])
    column_config: dict[str, Any] = {
        "Centro de Custo": st.column_config.TextColumn("Centro de Custo", width="medium"),
    }
    if with_regime:
        column_config["Regime"] = st.column_config.TextColumn("Regime", width="small")
    for rec in RESOURCES:
        column_config[f"Dot. {rec}"] = st.column_config.TextColumn(f"Dot. {rec}", width="small")
        column_config[f"Valor {rec} (R$)"] = st.column_config.NumberColumn(
            f"Valor {rec} (R$)",
            format="%.2f",
            step=0.01,
            width="small",
        )

    edited_df = st.data_editor(
        df,
        hide_index=True,
        disabled=disabled_cols,
        column_config=column_config,
        key=editor_key,
        width="stretch",
    )

    changed = False
    for idx, row in enumerate(visible_rows):
        for rec in RESOURCES:
            prev_slot = (row.get("recursos") or {}).get(rec)
            if not _is_active_slot(prev_slot):
                continue
            new_dot = _parse_slot_dot_edit(edited_df.iloc[idx][f"Dot. {rec}"], prev_slot)
            if new_dot != prev_slot:
                row["recursos"][rec] = new_dot
                changed = True

            k = _val_key(row["id"], rec)
            prev_val = _clean_float(enc_vals.get(k))
            new_val = _clean_float(edited_df.iloc[idx][f"Valor {rec} (R$)"])
            if new_val != prev_val:
                if new_val is None:
                    enc_vals.pop(k, None)
                else:
                    enc_vals[k] = new_val
                changed = True

    # Totais por recurso exibidos
    tot_by_rec: dict[str, Decimal] = {r: Decimal("0.00") for r in RESOURCES}
    grand = Decimal("0.00")
    for row in visible_rows:
        for rec in RESOURCES:
            if not _is_active_slot((row.get("recursos") or {}).get(rec)):
                continue
            v = _clean_float(enc_vals.get(_val_key(row["id"], rec)))
            if v is not None and v != 0:
                d_v = to_dec(v)
                tot_by_rec[rec] += d_v
                grand += d_v

    tc1, tc2, tc3, tc4 = st.columns(4)
    tc1.metric(f"Total {bucket.upper()} exibido", fmt_brl_num(grand))
    tc2.metric("25%", fmt_brl_num(tot_by_rec["25%"]))
    tc3.metric("FUNDEB", fmt_brl_num(tot_by_rec["FUNDEB"]))
    tc4.metric("EXTRA 25%", fmt_brl_num(tot_by_rec["EXTRA 25%"]))

    return changed


def _render_encargos_tab(enc_data: dict[str, Any]) -> None:
    totals = enc_data["totals"]

    c_m1, c_m2, c_m3, c_m4 = st.columns(4)
    with c_m1:
        _render_kpi_card("Total IPREM", fmt_brl_num(totals["total_iprem"]), "Por Centro de Custo")
    with c_m2:
        _render_kpi_card("Total INSS", fmt_brl_num(totals["total_inss"]), "Por Centro de Custo e Regime")
    with c_m3:
        _render_kpi_card(
            "Contabilizado nas Dotações",
            fmt_brl_num(totals["contabilizado_total"]),
            "Somado automaticamente no Resumo",
            variant="smed-kpi-ok" if totals["contabilizado_total"] > 0 else "",
        )
    with c_m4:
        if totals["pendente_count"] > 0:
            _render_kpi_card(
                "Sem Dotação Vinculada",
                fmt_brl_num(totals["pendente_total"]),
                f"{totals['pendente_count']} lançamento(s) pendente(s)",
                variant="smed-kpi-alert",
            )
        else:
            _render_kpi_card("Pendências", "R$ 0,00", "Todos os valores têm dotação")

    st.write("")
    btn_c1, btn_c2, _ = st.columns([2, 2, 4])
    if btn_c1.button("Limpar valores (mantém dotações)", key="btn_clear_enc_vals"):
        st.session_state["enc_valores"] = {"iprem": {}, "inss": {}}
        st.rerun()
    if btn_c2.button("Restaurar tabelas padrão", key="btn_reset_enc_default"):
        st.session_state["iprem_rows"] = copy.deepcopy(DEFAULT_IPREM_ROWS)
        st.session_state["inss_rows"] = copy.deepcopy(DEFAULT_INSS_ROWS)
        st.session_state["enc_valores"] = {"iprem": {}, "inss": {}}
        st.rerun()

    preview_entries = [
        (dot, info)
        for dot, info in enc_data["by_dotacao"].items()
        if info["inss"] != 0 or info["iprem"] != 0
    ]
    preview_entries.sort(key=lambda kv: _natural_dot_key(kv[0]))
    if preview_entries:
        chips = []
        for dot, info in preview_entries:
            parts = []
            if info["inss"] != 0:
                parts.append(f"INSS {fmt_brl_num(info['inss'])}")
            if info["iprem"] != 0:
                parts.append(f"IPREM {fmt_brl_num(info['iprem'])}")
            chips.append(f"**{dot}**: {' + '.join(parts)}")
        st.info("Dotações de INSS/IPREM contabilizadas no Resumo: " + " | ".join(chips))

    if totals["pendente_count"] > 0:
        st.warning(
            f"Existem {totals['pendente_count']} lançamento(s) de INSS/IPREM totalizando "
            f"{fmt_brl_num(totals['pendente_total'])} sem dotação preenchida. "
            "Informe a dotação na linha correspondente para contabilizar no Resumo por Dotação."
        )

    st.divider()
    st.subheader("IPREM — por Centro de Custo")
    st.caption(
        "Tabela oficial de dotações do IPREM por recurso (25%, FUNDEB e EXTRA 25%), sem separação por regime. "
        "As dotações ativas e os valores são editáveis diretamente na tabela."
    )
    q_iprem = st.text_input("Buscar no IPREM (centro de custo ou dotação)", key="search_iprem").strip().lower()
    visible_iprem = [
        row
        for row in st.session_state["iprem_rows"]
        if not q_iprem
        or q_iprem in row["centro_custo"].lower()
        or any(
            _is_active_slot(row["recursos"].get(rec)) and q_iprem in str(row["recursos"].get(rec)).lower()
            for rec in RESOURCES
        )
    ]
    if _render_encargo_editor("iprem", st.session_state["iprem_rows"], visible_iprem, False, "editor_iprem"):
        st.rerun()

    with st.expander("Adicionar ou remover linha do IPREM"):
        a1, a2, a3, a4, a5 = st.columns([3, 1.2, 1.2, 1.2, 1.5])
        new_iprem_cc = a1.text_input("Centro de Custo", key="new_iprem_cc")
        new_iprem_25 = a2.text_input("Dot. 25%", key="new_iprem_d25")
        new_iprem_fb = a3.text_input("Dot. FUNDEB", key="new_iprem_dfb")
        new_iprem_ex = a4.text_input("Dot. EXTRA 25%", key="new_iprem_dex")
        if a5.button("Adicionar IPREM", key="btn_add_iprem"):
            cc = " ".join(new_iprem_cc.split())
            if not cc:
                st.warning("Informe o Centro de Custo para adicionar a linha do IPREM.")
            else:
                st.session_state["iprem_rows"].append({
                    "id": f"iprem_{int(time.time() * 1000)}_{len(st.session_state['iprem_rows'])}",
                    "centro_custo": cc,
                    "recursos": _build_custom_resources(new_iprem_25, new_iprem_fb, new_iprem_ex),
                })
                st.rerun()

        if st.session_state["iprem_rows"]:
            rm_options = {f"{r['centro_custo']} ({r['id']})": r["id"] for r in st.session_state["iprem_rows"]}
            r1, r2 = st.columns([4, 1.5])
            selected_rm = r1.selectbox("Remover linha do IPREM", list(rm_options.keys()), key="rm_iprem_sel")
            if r2.button("Remover linha", key="btn_rm_iprem"):
                rm_id = rm_options[selected_rm]
                st.session_state["iprem_rows"] = [r for r in st.session_state["iprem_rows"] if r["id"] != rm_id]
                for rec in RESOURCES:
                    st.session_state["enc_valores"]["iprem"].pop(_val_key(rm_id, rec), None)
                st.rerun()

    st.divider()
    st.subheader("INSS — por Centro de Custo e Regime")
    st.caption(
        "Tabela oficial de dotações do INSS por recurso (25%, FUNDEB e EXTRA 25%) e regime. "
        "As dotações ativas e os valores são editáveis diretamente na tabela."
    )
    regimes = sorted({str(r.get("regime") or "").strip() for r in st.session_state["inss_rows"] if r.get("regime")})
    has_none_reg = any(not str(r.get("regime") or "").strip() for r in st.session_state["inss_rows"])
    reg_filter_opts = ["Todos os regimes"] + (["Sem regime (-)"] if has_none_reg else []) + regimes

    f1, f2 = st.columns([3, 2])
    q_inss = f1.text_input("Buscar no INSS (centro de custo, regime ou dotação)", key="search_inss").strip().lower()
    sel_reg = f2.selectbox("Filtrar por regime", reg_filter_opts, key="filter_inss_regime")

    visible_inss = []
    for row in st.session_state["inss_rows"]:
        reg = str(row.get("regime") or "").strip()
        if sel_reg == "Sem regime (-)" and reg:
            continue
        if sel_reg not in ("Todos os regimes", "Sem regime (-)") and reg != sel_reg:
            continue
        if q_inss and not (
            q_inss in row["centro_custo"].lower()
            or q_inss in reg.lower()
            or any(
                _is_active_slot(row["recursos"].get(rec)) and q_inss in str(row["recursos"].get(rec)).lower()
                for rec in RESOURCES
            )
        ):
            continue
        visible_inss.append(row)

    if _render_encargo_editor("inss", st.session_state["inss_rows"], visible_inss, True, "editor_inss"):
        st.rerun()

    with st.expander("Adicionar ou remover linha do INSS"):
        b1, b2, b3, b4, b5, b6 = st.columns([2.5, 1.8, 1.1, 1.1, 1.1, 1.5])
        new_inss_cc = b1.text_input("Centro de Custo", key="new_inss_cc")
        new_inss_reg = b2.text_input("Regime (opcional)", key="new_inss_reg")
        new_inss_25 = b3.text_input("Dot. 25%", key="new_inss_d25")
        new_inss_fb = b4.text_input("Dot. FUNDEB", key="new_inss_dfb")
        new_inss_ex = b5.text_input("Dot. EXTRA 25%", key="new_inss_dex")
        if b6.button("Adicionar INSS", key="btn_add_inss"):
            cc = " ".join(new_inss_cc.split())
            reg = " ".join(new_inss_reg.split())
            if not cc:
                st.warning("Informe o Centro de Custo para adicionar a linha do INSS.")
            else:
                st.session_state["inss_rows"].append({
                    "id": f"inss_{int(time.time() * 1000)}_{len(st.session_state['inss_rows'])}",
                    "centro_custo": cc,
                    "regime": reg,
                    "recursos": _build_custom_resources(new_inss_25, new_inss_fb, new_inss_ex),
                })
                st.rerun()

        if st.session_state["inss_rows"]:
            rm_inss_opts = {
                f"{r['centro_custo']} | {r.get('regime') or '—'} ({r['id']})": r["id"]
                for r in st.session_state["inss_rows"]
            }
            ri1, ri2 = st.columns([4, 1.5])
            sel_rm_inss = ri1.selectbox("Remover linha do INSS", list(rm_inss_opts.keys()), key="rm_inss_sel")
            if ri2.button("Remover linha", key="btn_rm_inss"):
                rm_id = rm_inss_opts[sel_rm_inss]
                st.session_state["inss_rows"] = [r for r in st.session_state["inss_rows"] if r["id"] != rm_id]
                for rec in RESOURCES:
                    st.session_state["enc_valores"]["inss"].pop(_val_key(rm_id, rec), None)
                st.rerun()


def main() -> None:
    st.set_page_config(
        page_title="SMED — Apuração de Dotações Orçamentárias",
        page_icon="📊",
        layout="wide",
    )
    _inject_styles()
    _init_session_state()

    st.markdown(
        """
        <div class="smed-hero">
          <h1>SMED — Apuração de Dotações Orçamentárias</h1>
          <p>Contabilização de Folha de Pagamento, Encargos (INSS / IPREM) &amp; Conferência de Saldo para Empenho</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.session_state.setdefault("authenticated", False)
    if not st.session_state["authenticated"]:
        expected = get_configured_password()
        if not expected:
            st.error(
                "Senha de acesso (APP_PASSWORD) não configurada. "
                "Defina APP_PASSWORD no arquivo .env local ou em Settings → Secrets no Streamlit Cloud."
            )
            return
        _, login_col, _ = st.columns([1, 1.4, 1])
        with login_col:
            with st.form("login_form"):
                st.subheader("Acesso Restrito")
                pwd = st.text_input("Senha de acesso", type="password", key="login_password_input")
                submitted = st.form_submit_button("Entrar", type="primary", width="stretch")
                if submitted:
                    if verify_password(pwd, expected):
                        st.session_state["authenticated"] = True
                        st.rerun()
                    else:
                        st.error("Senha incorreta.")
        return

    _, logout_col = st.columns([6, 1])
    with logout_col:
        if st.button("Sair", key="btn_logout", width="stretch"):
            st.session_state["authenticated"] = False
            st.rerun()

    uploaded = st.file_uploader(
        "Envie a planilha de contabilização (.xlsx / .xlsm)",
        type=["xlsx", "xlsm"],
        help=(
            "O sistema identifica automaticamente segmentos, recursos, rubricas, dotações e OP EXTRA, "
            "ignorando linhas marcadas como NÃO EMPENHAR."
        ),
    )

    if uploaded is None:
        st.info(
            "Envie uma planilha `.xlsx` ou `.xlsm` da contabilização da folha para visualizar o resumo por dotação, "
            "lançar INSS/IPREM, conferir os saldos e baixar o Excel consolidado com fórmulas."
        )
        return

    file_bytes = uploaded.getvalue()
    filename = uploaded.name

    try:
        initial = _cached_parse(file_bytes, None, filename)
    except Exception as exc:
        st.error(f"Não foi possível analisar a planilha: {exc}")
        return

    active_sheet = initial["active_sheet"]
    sheets = initial.get("sheets") or [active_sheet]
    if len(sheets) > 1:
        active_sheet = st.selectbox("Aba da planilha", sheets, index=sheets.index(active_sheet), key="sheet_selector")
        try:
            analysis = _cached_parse(file_bytes, active_sheet, filename)
        except Exception as exc:
            st.error(f"Não foi possível analisar a aba selecionada: {exc}")
            return
    else:
        analysis = initial

    saldos_map: dict[str, float | None] = st.session_state["saldos_map"]
    enc_data = compute_encargos_data(
        st.session_state["iprem_rows"],
        st.session_state["inss_rows"],
        st.session_state["enc_valores"],
    )
    consolidated = get_consolidated_dotacoes(analysis, enc_data)

    # Cabeçalho e exportação
    stats = analysis["stats"]
    meta_col, dl_col = st.columns([4, 1.4])
    with meta_col:
        empty_info = f" • {stats['empty_segments']} zerados" if stats.get("empty_segments") else ""
        st.markdown(f"**{analysis['title']}**")
        st.caption(
            f"`{filename}` • {stats['active_segments']} segmentos com movimentação"
            f"{empty_info} • {stats['entries_count']} lançamentos empenháveis"
        )
    with dl_col:
        base_name = re.sub(r"\.[^.]+$", "", filename) or "planilha"
        out_name = f"Resumo_Dotacoes_{base_name}.xlsx"
        xlsx_bytes = build_export_workbook(
            analysis,
            saldos=saldos_map,
            encargos_lancamentos=enc_data["lancamentos"],
        )
        st.download_button(
            "Baixar Excel (.xlsx)",
            data=xlsx_bytes,
            file_name=out_name,
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            type="primary",
            width="stretch",
        )

    for al in analysis.get("alerts") or []:
        level = al.get("level", "info")
        msg = al.get("message", "")
        if level == "error":
            st.error(msg)
        elif level == "warning":
            st.warning(msg)
        else:
            st.info(msg)

    # Cálculos dos KPIs
    total_folha = Decimal("0.00")
    total_inss = Decimal("0.00")
    total_iprem = Decimal("0.00")
    conferidas = 0
    insuficientes = 0
    valor_suplementar = Decimal("0.00")

    for d in consolidated:
        st_info = get_dotacao_status(d, enc_data, saldos_map)
        total_folha += to_dec(st_info["folha"])
        total_inss += to_dec(st_info["inss"])
        total_iprem += to_dec(st_info["iprem"])
        if st_info["state"] != "pending":
            conferidas += 1
        if st_info["state"] == "insufficient":
            insuficientes += 1
            valor_suplementar += abs(to_dec(st_info["restante"]))

    total_encargos = total_inss + total_iprem
    total_dotacoes = total_folha + total_encargos
    op_extra_val = to_dec(stats.get("total_op_extra", 0.0))
    total_geral = total_dotacoes + op_extra_val
    diff_conc = abs(to_dec(stats.get("total_geral", 0.0)) - to_dec(stats.get("total_conciliacao", 0.0)))
    base_conc = (
        "Conciliação exata com Desconto + Líquido"
        if diff_conc < Decimal("0.015")
        else f"Diferença de conciliação: {fmt_brl_num(to_dec(stats.get('total_geral', 0.0)) - to_dec(stats.get('total_conciliacao', 0.0)))}"
    )
    conc_sub = f"{base_conc} • Inclui INSS/IPREM vinculados" if total_encargos != 0 else base_conc
    dot_sub = (
        f"{len(consolidated)} dotações • Folha {fmt_brl_num(total_folha)} + Encargos {fmt_brl_num(total_encargos)}"
        if total_encargos != 0
        else f"{len(consolidated)} dotações ({stats['budget_entries_count']} lançamentos)"
    )

    has_op_kpi = stats.get("op_extra_count", 0) > 0
    kpi_cols = st.columns(5 if has_op_kpi else 4)
    col_i = 0
    with kpi_cols[col_i]:
        _render_kpi_card("Total em Dotações Orçamentárias", fmt_brl_num(total_dotacoes), dot_sub)
    col_i += 1
    if has_op_kpi:
        with kpi_cols[col_i]:
            _render_kpi_card(
                "OP EXTRA (Extraorçamentário)",
                fmt_brl_num(op_extra_val),
                f"{stats['op_extra_count']} lançamentos (não consome dotação)",
            )
        col_i += 1
    with kpi_cols[col_i]:
        _render_kpi_card("Total Geral Apurado", fmt_brl_num(total_geral), conc_sub, variant="smed-kpi-highlight")
    col_i += 1
    with kpi_cols[col_i]:
        if conferidas == 0:
            conf_sub = "Informe os saldos na tabela abaixo"
        elif insuficientes > 0:
            conf_sub = f"{insuficientes} dotação(ões) com saldo insuficiente"
        else:
            conf_sub = "Todas as conferidas têm saldo suficiente"
        _render_kpi_card("Conferência de Saldos", f"{conferidas} / {len(consolidated)}", conf_sub)
    col_i += 1
    with kpi_cols[col_i]:
        if conferidas == 0:
            sup_sub = "Informe os saldos na tabela abaixo"
            sup_var = ""
        elif insuficientes > 0:
            sup_sub = f"Soma dos déficits em {insuficientes} dotação(ões)"
            sup_var = "smed-kpi-alert"
        else:
            sup_sub = "Nenhuma dotação com saldo insuficiente"
            sup_var = "smed-kpi-ok"
        _render_kpi_card("Valor a Ser Suplementado", fmt_brl_num(valor_suplementar), sup_sub, variant=sup_var)

    st.write("")
    tab_names = [
        "Resumo por Dotação",
        "INSS e IPREM",
        "Por Segmento e Dotação",
        "Detalhamento Analítico",
    ]
    zerados = analysis.get("segmentos_zerados") or []
    if zerados:
        tab_names.append(f"Segmentos Zerados ({len(zerados)})")

    tabs = st.tabs(tab_names)

    # --- Aba 1: Resumo por Dotação ---
    with tabs[0]:
        if enc_data["totals"]["pendente_count"] > 0:
            st.warning(
                f"Atenção: {enc_data['totals']['pendente_count']} lançamento(s) na aba \"INSS e IPREM\" "
                f"({fmt_brl_num(enc_data['totals']['pendente_total'])}) ainda estão sem dotação informada e não entraram nesta tabela."
            )

        tf1, tf2, tf3 = st.columns([3, 1.8, 1.2])
        q_res = tf1.text_input("Buscar dotação, segmento, INSS ou IPREM", key="search_resumo").strip().lower()
        sit_label = tf2.selectbox(
            "Situação",
            ["Todas as situações", "Saldo insuficiente", "Saldo suficiente", "Sem saldo informado"],
            key="filter_situacao",
        )
        if tf3.button("Limpar saldos", key="btn_clear_saldos", width="stretch"):
            st.session_state["saldos_map"] = {}
            st.rerun()

        sit_map = {
            "Todas as situações": "all",
            "Saldo insuficiente": "insufficient",
            "Saldo suficiente": "sufficient",
            "Sem saldo informado": "pending",
        }
        sit_filter = sit_map[sit_label]

        visible_resumo: list[tuple[dict[str, Any], dict[str, Any]]] = []
        for d in consolidated:
            st_info = get_dotacao_status(d, enc_data, saldos_map)
            if sit_filter != "all" and st_info["state"] != sit_filter:
                continue
            if q_res and not (
                q_res in d["dotacao"].lower()
                or any(q_res in s.lower() for s in d.get("segmentos", []))
                or any(q_res in r.lower() for r in d.get("recursos", []))
                or (st_info["inss"] != 0 and q_res in "inss")
                or (st_info["iprem"] != 0 and q_res in "iprem")
                or any(q_res in x["label"].lower() for x in st_info["inss_items"])
                or any(q_res in x["label"].lower() for x in st_info["iprem_items"])
            ):
                continue
            visible_resumo.append((d, st_info))

        res_records: list[dict[str, Any]] = []
        for d, st_info in visible_resumo:
            if d.get("is_manual_only"):
                orig_parts = []
                if st_info["iprem_items"]:
                    orig_parts.append("IPREM: " + " • ".join(x["label"] for x in st_info["iprem_items"]))
                if st_info["inss_items"]:
                    orig_parts.append("INSS: " + " • ".join(x["label"] for x in st_info["inss_items"]))
                origem = " | ".join(orig_parts) or "Lançamento manual"
            else:
                origem = " • ".join(d.get("segmentos", []))

            res_records.append({
                "Dotação / Fonte": d["dotacao"],
                "Qtd.": int(d["qtd"]),
                "Valor Folha (R$)": fmt_brl_num(st_info["folha"]) if not d.get("is_manual_only") else "—",
                "INSS (R$)": fmt_brl_num(st_info["inss"]) if st_info["inss"] != 0 else "—",
                "IPREM (R$)": fmt_brl_num(st_info["iprem"]) if st_info["iprem"] != 0 else "—",
                "Valor Total (R$)": fmt_brl_num(st_info["total"]),
                "Saldo Orçamentário (R$)": st_info["saldo"],
                "Saldo Restante (R$)": fmt_brl_num(st_info["restante"]) if st_info["restante"] is not None else "—",
                "Situação": st_info["label"],
                "Origem": origem,
            })

        if res_records:
            df_res = pd.DataFrame(res_records)
            disabled_res = [c for c in df_res.columns if c != "Saldo Orçamentário (R$)"]
            edited_res = st.data_editor(
                df_res,
                hide_index=True,
                disabled=disabled_res,
                column_config={
                    "Dotação / Fonte": st.column_config.TextColumn("Dotação / Fonte", width="small"),
                    "Qtd.": st.column_config.NumberColumn("Qtd.", format="%d", width="small"),
                    "Saldo Orçamentário (R$)": st.column_config.NumberColumn(
                        "Saldo Orçamentário (R$)",
                        format="%.2f",
                        step=0.01,
                        width="medium",
                        help="Edite aqui o saldo disponível desta dotação",
                    ),
                },
                key="editor_resumo",
                width="stretch",
            )
            saldo_changed = False
            for idx, (d, _) in enumerate(visible_resumo):
                dot = d["dotacao"]
                prev_s = _clean_float(saldos_map.get(dot))
                new_s = _clean_float(edited_res.iloc[idx]["Saldo Orçamentário (R$)"])
                if new_s != prev_s:
                    if new_s is None:
                        saldos_map.pop(dot, None)
                    else:
                        saldos_map[dot] = new_s
                    saldo_changed = True
            if saldo_changed:
                st.rerun()
        else:
            st.info("Nenhuma dotação corresponde aos filtros atuais.")

        # Quadro de totais abaixo da tabela
        v_folha = sum((to_dec(st_info["folha"]) for _, st_info in visible_resumo), Decimal("0.00"))
        v_inss = sum((to_dec(st_info["inss"]) for _, st_info in visible_resumo), Decimal("0.00"))
        v_iprem = sum((to_dec(st_info["iprem"]) for _, st_info in visible_resumo), Decimal("0.00"))
        v_total = sum((to_dec(st_info["total"]) for _, st_info in visible_resumo), Decimal("0.00"))
        v_saldo = sum((to_dec(st_info["saldo"]) for _, st_info in visible_resumo if st_info["saldo"] is not None), Decimal("0.00"))
        v_conf = sum(1 for _, st_info in visible_resumo if st_info["state"] != "pending")
        v_insuf = sum(1 for _, st_info in visible_resumo if st_info["state"] == "insufficient")
        v_sup = sum((abs(to_dec(st_info["restante"])) for _, st_info in visible_resumo if st_info["state"] == "insufficient"), Decimal("0.00"))
        v_rest_txt = fmt_brl_num(v_saldo - v_total) if v_conf > 0 else "—"

        st.markdown(
            f"""
            <div class="smed-total-box">
              <div><strong>TOTAL DOTAÇÕES ORÇAMENTÁRIAS ({len(visible_resumo)})</strong></div>
              <div>
                Folha: <strong>{html.escape(fmt_brl_num(v_folha))}</strong>
                &nbsp;|&nbsp; INSS: <strong>{html.escape(fmt_brl_num(v_inss) if v_inss != 0 else '—')}</strong>
                &nbsp;|&nbsp; IPREM: <strong>{html.escape(fmt_brl_num(v_iprem) if v_iprem != 0 else '—')}</strong>
                &nbsp;|&nbsp; Total: <strong>{html.escape(fmt_brl_num(v_total))}</strong>
                &nbsp;|&nbsp; Saldo: <strong>{html.escape(fmt_brl_num(v_saldo) if v_conf > 0 else '—')}</strong>
                &nbsp;|&nbsp; Restante: <strong>{html.escape(v_rest_txt)}</strong>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        op_extra = analysis.get("op_extra") or {}
        if op_extra.get("qtd", 0) > 0:
            all_inss = to_dec(enc_data["totals"]["contabilizado_inss"])
            all_iprem = to_dec(enc_data["totals"]["contabilizado_iprem"])
            gt_val = to_dec(stats.get("total_geral", 0.0)) + all_inss + all_iprem
            st.markdown(
                f"""
                <div class="smed-total-box" style="background:#f1f5f9;">
                  <div><strong>OP EXTRA ({op_extra['qtd']} lanç.)</strong> — Não consome dotação</div>
                  <div>
                    OP EXTRA: <strong>{html.escape(fmt_brl_num(op_extra['valor']))}</strong>
                    &nbsp;|&nbsp; <strong>TOTAL GERAL (Dotações + OP EXTRA): {html.escape(fmt_brl_num(gt_val))}</strong>
                  </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        if v_conf == 0:
            sup_cls = "smed-sup-box"
            sup_right = "<strong>—</strong> &nbsp;(Informe os saldos)"
        elif v_insuf > 0:
            sup_cls = "smed-sup-box smed-sup-alert"
            sup_right = f"<strong>{html.escape(fmt_brl_num(v_sup))}</strong> &nbsp;({v_insuf} dotação(ões) com saldo insuficiente)"
        else:
            sup_cls = "smed-sup-box smed-sup-ok"
            sup_right = "<strong>R$ 0,00</strong> &nbsp;(Nenhuma insuficiência)"

        st.markdown(
            f"""
            <div class="{sup_cls}">
              <div><strong>TOTAL A SER SUPLEMENTADO (Soma dos valores com saldo insuficiente)</strong></div>
              <div>{sup_right}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.caption(
            "Dica: os valores de INSS e IPREM são somados automaticamente da aba **INSS e IPREM** e exportados com "
            "fórmulas dinâmicas (`SUMIFS`, `SUMIF`, `COUNTIF`, `ABS`) na aba **Resumo por Dotação** do Excel."
        )
        with st.expander("Copiar Resumo (texto tabulado)"):
            st.code(build_copy_summary_text(analysis, consolidated, enc_data, saldos_map), language=None)

    # --- Aba 2: INSS e IPREM ---
    with tabs[1]:
        _render_encargos_tab(enc_data)

    # --- Aba 3: Por Segmento e Dotação ---
    with tabs[2]:
        por_seg = analysis.get("por_segmento") or []
        recursos_seg = sorted({x["recurso"] for x in por_seg})
        s1, s2 = st.columns([3, 2])
        q_seg = s1.text_input("Filtrar segmento, recurso ou dotação", key="search_seg").strip().lower()
        sel_rec = s2.selectbox("Recurso", ["Todos os recursos"] + recursos_seg, key="filter_rec_seg")

        seg_filtered = [
            item
            for item in por_seg
            if (sel_rec == "Todos os recursos" or item["recurso"] == sel_rec)
            and (
                not q_seg
                or q_seg in item["segmento"].lower()
                or q_seg in item["dotacao"].lower()
                or q_seg in item["recurso"].lower()
            )
        ]
        seg_total = sum((to_dec(x["valor"]) for x in seg_filtered), Decimal("0.00"))
        st.caption(f"Total exibido ({len(seg_filtered)}): **{fmt_brl_num(seg_total)}**")
        if seg_filtered:
            df_seg = pd.DataFrame([
                {
                    "Segmento": item["segmento"],
                    "Recurso": item["recurso"],
                    "Dotação / Fonte": item["dotacao"],
                    "Tipo": item["tipo"],
                    "Composição (Rubricas)": " | ".join(f"{r['descricao']}: {fmt_brl_num(r['valor'])}" for r in item["rubricas"]),
                    "Valor Total (R$)": fmt_brl_num(item["valor"]),
                }
                for item in seg_filtered
            ])
            st.dataframe(df_seg, hide_index=True, width="stretch")
        else:
            st.info("Nenhum registro encontrado para o filtro aplicado.")

    # --- Aba 4: Detalhamento Analítico ---
    with tabs[3]:
        det = analysis.get("detalhamento") or []
        d1, d2 = st.columns([3, 2])
        q_det = d1.text_input("Buscar segmento, rubrica, recurso ou dotação", key="search_det").strip().lower()
        sel_tipo = d2.selectbox("Tipo", ["Todos os tipos", "Dotação Orçamentária", "OP EXTRA"], key="filter_tipo_det")

        det_filtered = [
            item
            for item in det
            if (sel_tipo == "Todos os tipos" or item["tipo"] == sel_tipo)
            and (
                not q_det
                or q_det in item["segmento"].lower()
                or q_det in item["descricao"].lower()
                or q_det in item["dotacao"].lower()
                or q_det in item["recurso"].lower()
            )
        ]
        det_total = sum((to_dec(x["valor"]) for x in det_filtered), Decimal("0.00"))
        st.caption(f"Total exibido ({len(det_filtered)}): **{fmt_brl_num(det_total)}**")
        if det_filtered:
            df_det = pd.DataFrame([
                {
                    "Segmento": item["segmento"],
                    "Recurso": item["recurso"],
                    "Descrição (Rubrica)": item["descricao"],
                    "Dotação / Fonte": item["dotacao"],
                    "Tipo": item["tipo"],
                    "Valor (R$)": fmt_brl_num(item["valor"]),
                    "Linha": int(item["linha_origem"]),
                }
                for item in det_filtered
            ])
            st.dataframe(df_det, hide_index=True, width="stretch")
        else:
            st.info("Nenhum lançamento encontrado para o filtro aplicado.")

    # --- Aba 5: Segmentos Zerados ---
    if zerados:
        with tabs[4]:
            df_zer = pd.DataFrame([
                {"Segmento sem movimentação": z["segmento"], "Recurso": z["recurso"]}
                for z in zerados
            ])
            st.dataframe(df_zer, hide_index=True, width="stretch")


if __name__ == "__main__":
    main()
