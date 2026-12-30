"""Extrator, auditor e exportador de planilhas de contabilização da SMED."""

from __future__ import annotations

import io
import re
import unicodedata
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
from typing import Any

import openpyxl
from openpyxl.formatting.rule import CellIsRule, FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import column_index_from_string, get_column_letter


def to_dec(val: Any) -> Decimal:
    """Converte um valor numérico para Decimal com 2 casas decimais."""
    if val is None or val == "":
        return Decimal("0.00")
    return Decimal(str(val)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def fmt_brl(val: Decimal) -> str:
    """Formata um Decimal no padrão monetário brasileiro."""
    neg = val < 0
    s = f"{abs(val):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"-R$ {s}" if neg else f"R$ {s}"


def _eval_simple_sub_formula(ws_val: Any, formula: str) -> Decimal | None:
    """Avalia fórmula simples de subtração/soma (=B6-B7-B8...) quando não há cache."""
    if not isinstance(formula, str) or not formula.startswith("="):
        return None
    expr = formula[1:].strip().replace(" ", "")
    tokens = re.findall(r"[+-]?B\d+", expr, flags=re.IGNORECASE)
    if not tokens or "".join(tokens).lower() != expr.lower():
        return None
    total = Decimal("0.00")
    for tok in tokens:
        sign = -1 if tok.startswith("-") else 1
        row_num = int(re.sub(r"^[+-]?B", "", tok, flags=re.IGNORECASE))
        cell_val = ws_val.cell(row_num, 2).value
        total += sign * to_dec(cell_val)
    return total


def _eval_cell_numeric(ws_val: Any, ws_frm: Any, row: int, col: int) -> Decimal | None:
    """Lê valor numérico de uma célula, avaliando fórmulas simples =SUM(...) ou +/- quando sem cache."""
    val = ws_val.cell(row, col).value
    if val is not None and val != "":
        if isinstance(val, (int, float, Decimal)):
            return to_dec(val)
        if isinstance(val, str) and not val.startswith("#"):
            txt = val.replace("R$", "").replace(" ", "").strip()
            if txt:
                if "," in txt and "." in txt:
                    txt = txt.replace(".", "").replace(",", ".")
                elif "," in txt:
                    txt = txt.replace(",", ".")
                try:
                    return to_dec(txt)
                except Exception:
                    return None
        return None

    f_val = ws_frm.cell(row, col).value
    if not isinstance(f_val, str) or not f_val.startswith("="):
        return None

    expr = f_val[1:].strip().replace(" ", "").replace("$", "")
    # =SUM(X1:X2) ou =SOMA(X1:X2)
    m_sum = re.fullmatch(r"(?:SUM|SOMA)\(([A-F])(\d+):([A-F])(\d+)\)", expr, flags=re.IGNORECASE)
    if m_sum:
        c1 = column_index_from_string(m_sum.group(1).upper())
        r1 = int(m_sum.group(2))
        c2 = column_index_from_string(m_sum.group(3).upper())
        r2 = int(m_sum.group(4))
        total = Decimal("0.00")
        has_any = False
        for rr in range(min(r1, r2), max(r1, r2) + 1):
            for cc in range(min(c1, c2), max(c1, c2) + 1):
                cv = ws_val.cell(rr, cc).value
                if isinstance(cv, (int, float, Decimal)):
                    total += to_dec(cv)
                    has_any = True
        return total if has_any else None

    # Soma/subtração simples de células nas colunas A–F (ex.: =D6+D7, =B6-B7-B8)
    tokens = re.findall(r"[+-]?[A-F]\d+", expr, flags=re.IGNORECASE)
    if not tokens or "".join(tokens).lower() != expr.lower():
        return None
    total = Decimal("0.00")
    has_any = False
    for tok in tokens:
        sign = -1 if tok.startswith("-") else 1
        body = tok[1:] if tok[0] in "+-" else tok
        c_idx = column_index_from_string(body[0].upper())
        r_idx = int(body[1:])
        cv = ws_val.cell(r_idx, c_idx).value
        if isinstance(cv, (int, float, Decimal)):
            total += sign * to_dec(cv)
            has_any = True
    return total if has_any else None


_REGIME_PHRASES: tuple[str, ...] = (
    "CARGOS EM COMISSAO",
    "CARGO EM COMISSAO",
    "CARGOS COMISSIONADOS",
    "CARGO COMISSIONADO",
    "REGIME PROPRIO",
    "REGIME GERAL",
    "REGIME ESTATUTARIO",
    "REGIME CELETISTA",
    "REGIME CLT",
    "REGIME CONTRATADO",
    "REGIME COMISSIONADO",
    "CONTRATOS TEMPORARIOS",
    "CONTRATO TEMPORARIO",
    "CONTRATOS ADMINISTRATIVOS",
    "CONTRATO ADMINISTRATIVO",
    "AGENTES POLITICOS",
    "AGENTE POLITICO",
    "PROCESSO SELETIVO",
    "CONSELHEIROS TUTELARES",
    "CONSELHEIRO TUTELAR",
    "PRO-LABORE",
    "PRO LABORE",
)

_REGIME_WORDS: frozenset[str] = frozenset({
    "EFETIVO",
    "EFETIVOS",
    "EFETIVA",
    "EFETIVAS",
    "ESTATUTARIO",
    "ESTATUTARIOS",
    "ESTATUTARIA",
    "ESTATUTARIAS",
    "CONTRATADO",
    "CONTRATADOS",
    "CONTRATADA",
    "CONTRATADAS",
    "CONTRATO",
    "CONTRATOS",
    "TEMPORARIO",
    "TEMPORARIOS",
    "TEMPORARIA",
    "TEMPORARIAS",
    "COMISSIONADO",
    "COMISSIONADOS",
    "COMISSIONADA",
    "COMISSIONADAS",
    "CELETISTA",
    "CELETISTAS",
    "CLT",
    "RPPS",
    "RGPS",
    "ACT",
    "PSS",
    "REDA",
    "INSS",
    "IPREM",
    "CONCURSADO",
    "CONCURSADOS",
    "CONCURSADA",
    "CONCURSADAS",
    "ESTAVEL",
    "ESTAVEIS",
    "ESTAGIARIO",
    "ESTAGIARIOS",
    "ESTAGIARIA",
    "ESTAGIARIAS",
    "APOSENTADO",
    "APOSENTADOS",
    "INATIVO",
    "INATIVOS",
    "PENSIONISTA",
    "PENSIONISTAS",
    "AUTONOMO",
    "AUTONOMOS",
    "DESIGNADO",
    "DESIGNADOS",
})

_REGIME_CONNECTORS: frozenset[str] = frozenset({"/", "&", "-", "–", "—", "E", "OU", ","})


def _strip_accents(text: str) -> str:
    """Remove acentos e marcas diacríticas de um texto."""
    return "".join(
        ch for ch in unicodedata.normalize("NFKD", text) if not unicodedata.combining(ch)
    )


def _normalize_cc_key(text: str) -> str:
    """Normaliza chave de Centro de Custo para agrupamento sem acentos e case-insensitive."""
    return " ".join(_strip_accents(str(text or "")).split()).upper()


def _is_regime_chunk(chunk: str) -> bool:
    """Verifica se um trecho representa exclusivamente termos de regime de trabalho."""
    norm = " ".join(_strip_accents(str(chunk or "")).split()).upper()
    if not norm:
        return False

    matched = False
    remaining = norm
    for phrase in _REGIME_PHRASES:
        pattern = rf"(?<![A-Z0-9]){re.escape(phrase)}(?![A-Z0-9])"
        if re.search(pattern, remaining):
            matched = True
            remaining = re.sub(pattern, " ", remaining)

    remaining = re.sub(r"([/,&])", r" \1 ", remaining)
    for tok in remaining.split():
        clean_tok = tok.strip(",;")
        if not clean_tok or clean_tok in _REGIME_CONNECTORS:
            continue
        if clean_tok in _REGIME_WORDS:
            matched = True
            continue
        return False

    return matched


def _extract_centro_custo_and_regime(seg_name: str, seg_resource: str = "") -> tuple[str, str]:
    """Extrai o nome do Centro de Custo sem o sufixo/prefixo de regime."""
    cleaned = re.sub(r"\s*\(#\d+\)\s*$", "", str(seg_name or "")).strip()
    if not cleaned:
        return "", ""

    found_regimes: list[str] = []

    def _replace_paren(m: re.Match[str]) -> str:
        inner = m.group(1).strip()
        if _is_regime_chunk(inner):
            found_regimes.append(inner)
            return " "
        return m.group(0)

    no_paren = " ".join(re.sub(r"\(([^()]+)\)", _replace_paren, cleaned).split())

    parts = [p.strip() for p in re.split(r"\s+[-–—/|:]\s+|\s*[:|]\s*", no_paren) if p.strip()]
    kept_parts: list[str] = []
    for part in parts:
        if _is_regime_chunk(part):
            found_regimes.append(part)
        else:
            kept_parts.append(part)

    base = " - ".join(kept_parts)
    words = base.split()

    changed = True
    while changed and words:
        changed = False
        for size in (3, 2, 1):
            if len(words) >= size:
                tail = " ".join(words[-size:])
                if _is_regime_chunk(tail):
                    found_regimes.append(tail)
                    words = words[:-size]
                    changed = True
                    break

    changed = True
    while changed and words:
        changed = False
        for size in (3, 2, 1):
            if len(words) >= size:
                head = " ".join(words[:size])
                if _is_regime_chunk(head):
                    found_regimes.append(head)
                    words = words[size:]
                    changed = True
                    break

    base = " ".join(words).strip(" -–—/|:;,.")

    if not base and seg_resource and seg_resource.strip().lower() != "não informado":
        res_base, res_reg = _extract_centro_custo_and_regime(seg_resource, "")
        if res_base:
            base = res_base
            if res_reg:
                found_regimes.append(res_reg)

    if not base:
        base = cleaned

    dedup_regimes: list[str] = []
    seen_reg: set[str] = set()
    for reg in found_regimes:
        rk = _normalize_cc_key(reg)
        if rk and rk not in seen_reg:
            seen_reg.add(rk)
            dedup_regimes.append(reg)

    return base, " / ".join(dedup_regimes)


def parse_spreadsheet(file_bytes: bytes, sheet_name: str | None = None, filename: str = "") -> dict[str, Any]:
    """Analisa uma planilha de contabilização da SMED e retorna dados estruturados."""
    stream = io.BytesIO(file_bytes)
    wb_val = openpyxl.load_workbook(stream, data_only=True)
    stream.seek(0)
    wb_frm = openpyxl.load_workbook(stream, data_only=False)

    sheets = wb_val.sheetnames
    if not sheets:
        raise ValueError("A planilha não possui abas.")

    target_sheet = sheet_name if sheet_name in sheets else sheets[0]
    ws = wb_val[target_sheet]
    ws_f = wb_frm[target_sheet]

    raw_title = ws["A1"].value
    title = " ".join(str(raw_title).split()) if raw_title else (filename or "Contabilização Folha de Pagamento")

    # Detectar segmentos pela linha de cabeçalho "DESCRIÇÃO" na coluna A
    segments: list[dict[str, Any]] = []
    cur_seg: dict[str, Any] | None = None

    for r in range(1, ws.max_row + 1):
        a_val = ws.cell(r, 1).value
        if isinstance(a_val, str) and a_val.strip().upper() == "DESCRIÇÃO":
            seg_name_raw = ws.cell(r - 2, 1).value if r >= 3 else None
            seg_res_raw = ws.cell(r - 1, 1).value if r >= 2 else None
            cur_seg = {
                "idx": len(segments) + 1,
                "start_row": max(1, r - 2),
                "header_row": r,
                "name": " ".join(str(seg_name_raw).split()) if seg_name_raw else f"Segmento {len(segments) + 1}",
                "resource": " ".join(str(seg_res_raw).split()) if seg_res_raw else "Não informado",
                "entries": [],
                "desconto_total": Decimal("0.00"),
                "folha_liquida_total": Decimal("0.00"),
                "has_conciliacao": False,
            }
            segments.append(cur_seg)
            continue

        if cur_seg is None:
            continue

        next1 = ws.cell(r + 1, 1).value if r + 1 <= ws.max_row else None
        next2 = ws.cell(r + 2, 1).value if r + 2 <= ws.max_row else None
        if (isinstance(next1, str) and next1.strip().upper() == "DESCRIÇÃO") or (
            isinstance(next2, str) and next2.strip().upper() == "DESCRIÇÃO"
        ):
            continue

        row_vals = [ws.cell(r, c).value for c in range(1, 7)]
        if not any(x is not None for x in row_vals):
            continue

        desc, val, dot, desc_v, _liq_v, _emp = row_vals
        desc_s = str(desc).strip() if desc is not None else ""
        desc_norm = _strip_accents(desc_s).upper()

        if desc_norm.startswith("DESCONTO TOTAL"):
            for col_try in (4, 2, 5, 6):
                found = _eval_cell_numeric(ws, ws_f, r, col_try)
                if found is not None:
                    cur_seg["desconto_total"] = found
                    if found != Decimal("0.00"):
                        cur_seg["has_conciliacao"] = True
                    break
            continue
        if desc_norm.startswith("FOLHA LIQUIDA TOTAL"):
            for col_try in (4, 5, 2, 6):
                found = _eval_cell_numeric(ws, ws_f, r, col_try)
                if found is not None:
                    cur_seg["folha_liquida_total"] = found
                    if found != Decimal("0.00"):
                        cur_seg["has_conciliacao"] = True
                    break
            continue

        cur_seg["rows"].append((r, desc, val, dot)) if "rows" in cur_seg else cur_seg.update({"rows": [(r, desc, val, dot)]})

    if not segments:
        raise ValueError(
            "Nenhum segmento encontrado. Verifique se a planilha segue o padrão da SMED "
            "(cabeçalhos com 'DESCRIÇÃO' na coluna A)."
        )

    alerts: list[dict[str, str]] = []
    all_entries: list[dict[str, Any]] = []
    empty_segments: list[dict[str, str]] = []
    active_segment_names: set[str] = set()
    total_conciliacao = Decimal("0.00")
    conciliacao_segments = 0

    for seg in segments:
        seg_sum = Decimal("0.00")
        rows = seg.get("rows", [])
        for r, desc, val, dot in rows:
            if desc is None or (isinstance(desc, (int, float)) and desc == 0):
                continue
            desc_s = str(desc).strip()
            desc_norm = _strip_accents(desc_s).upper()
            if any(desc_norm.startswith(p) for p in ("TOTAIS", "DESCONTO TOTAL", "FOLHA LIQUIDA TOTAL")):
                continue

            # Fallback se fórmula não tiver valor em cache
            if val is None:
                f_val = ws_f.cell(r, 2).value
                if isinstance(f_val, str) and f_val.startswith("="):
                    eval_v = _eval_simple_sub_formula(ws, f_val)
                    if eval_v is not None:
                        val = float(eval_v)

            if isinstance(val, str) and val.startswith("#"):
                alerts.append({
                    "level": "error",
                    "message": f"Erro de fórmula ({val}) na linha {r} ({seg['name']} / {desc_s}).",
                })
                continue

            if val is None or val == 0:
                continue

            val_dec = to_dec(val)
            if val_dec == Decimal("0.00"):
                continue

            dot_s = str(dot).strip() if dot is not None else ""
            if not dot_s:
                if "FOLHA BRUTA" in desc_s.upper() and "EMPENHO" not in desc_s.upper():
                    alerts.append({
                        "level": "info",
                        "message": (
                            f"Linha {r} ({seg['name']}): '{desc_s}' está sem marcação 'NÃO EMPENHAR' "
                            f"(valor de {fmt_brl(val_dec)} desconsiderado automaticamente por compor a Folha Bruta para Empenho)."
                        ),
                    })
                else:
                    alerts.append({
                        "level": "warning",
                        "message": (
                            f"Linha {r} ({seg['name']} / {desc_s}): valor de {fmt_brl(val_dec)} "
                            "sem DOTAÇÃO/FONTE preenchida (não incluído nos totais)."
                        ),
                    })
                continue

            if dot_s.upper() in ("NÃO EMPENHAR", "NAO EMPENHAR"):
                continue

            if val_dec < Decimal("0.00"):
                alerts.append({
                    "level": "warning",
                    "message": (
                        f"Valor negativo encontrado na linha {r} ({seg['name']} / {desc_s} / Dot. {dot_s}): "
                        f"{fmt_brl(val_dec)}. Mantido no somatório conforme regra padrão."
                    ),
                })

            tipo = "OP EXTRA" if dot_s.upper() == "OP EXTRA" else "Dotação Orçamentária"
            dot_norm = "OP EXTRA" if tipo == "OP EXTRA" else dot_s

            seg_sum += val_dec
            seg["entries"].append({
                "segmento": seg["name"],
                "recurso": seg["resource"],
                "descricao": desc_s,
                "dotacao": dot_norm,
                "tipo": tipo,
                "valor": float(val_dec),
                "linha_origem": r,
            })

        if seg.get("has_conciliacao"):
            conciliacao_segments += 1
            conc = seg["desconto_total"] + seg["folha_liquida_total"]
            total_conciliacao += conc
            if seg_sum != conc:
                diff = seg_sum - conc
                alerts.append({
                    "level": "warning",
                    "message": (
                        f"Diferença de conciliação em '{seg['name']}': soma das dotações ({fmt_brl(seg_sum)}) "
                        f"difere de Desconto + Líquido ({fmt_brl(conc)}) em {fmt_brl(diff)}."
                    ),
                })

        if seg["entries"]:
            seg_label = seg["name"]
            if seg_label in active_segment_names:
                seg_label = f"{seg_label} (#{seg['idx']})"
                for e in seg["entries"]:
                    e["segmento"] = seg_label
            active_segment_names.add(seg_label)
            all_entries.extend(seg["entries"])
        else:
            cc_empty, _ = _extract_centro_custo_and_regime(seg["name"], seg["resource"])
            empty_segments.append({
                "segmento": seg["name"],
                "recurso": seg["resource"],
                "centro_custo": cc_empty,
            })

    # Agregar por Dotação
    dot_map: dict[str, dict[str, Any]] = {}
    op_extra_items: list[dict[str, Any]] = []
    op_extra_total = Decimal("0.00")

    for e in all_entries:
        v = to_dec(e["valor"])
        if e["tipo"] == "OP EXTRA":
            op_extra_total += v
            op_extra_items.append(e)
        else:
            d = e["dotacao"]
            if d not in dot_map:
                dot_map[d] = {
                    "dotacao": d,
                    "qtd": 0,
                    "valor": Decimal("0.00"),
                    "recursos": set(),
                    "segmentos": set(),
                }
            dot_map[d]["qtd"] += 1
            dot_map[d]["valor"] += v
            dot_map[d]["recursos"].add(e["recurso"])
            dot_map[d]["segmentos"].add(e["segmento"])

    dotacoes = [
        {
            "dotacao": k,
            "qtd": v["qtd"],
            "valor": float(v["valor"]),
            "recursos": sorted(v["recursos"]),
            "segmentos": sorted(v["segmentos"]),
        }
        for k, v in sorted(dot_map.items(), key=lambda kv: kv[0])
    ]

    # Agregar Por Segmento e Dotação mantendo ordem original
    por_segmento: list[dict[str, Any]] = []
    cc_map: dict[str, dict[str, Any]] = {}
    cc_order: list[str] = []
    for seg in segments:
        if not seg["entries"]:
            continue
        seg_name = seg["entries"][0]["segmento"]
        seg_res = seg["resource"]
        cc_name, detected_regime = _extract_centro_custo_and_regime(seg_name, seg_res)
        cc_key = _normalize_cc_key(cc_name)
        if cc_key not in cc_map:
            cc_order.append(cc_key)
            cc_map[cc_key] = {
                "nome": cc_name,
                "recursos": set(),
                "dotacoes": set(),
                "segmentos": [],
                "regimes_detectados": set(),
            }
        cc_entry = cc_map[cc_key]
        if seg_res and seg_res.strip().lower() != "não informado":
            cc_entry["recursos"].add(seg_res)
        cc_entry["dotacoes"].update(e["dotacao"] for e in seg["entries"] if e["tipo"] != "OP EXTRA")
        if seg_name not in cc_entry["segmentos"]:
            cc_entry["segmentos"].append(seg_name)
        if detected_regime:
            cc_entry["regimes_detectados"].add(detected_regime)

        grouped: dict[str, dict[str, Any]] = {}
        for e in seg["entries"]:
            d = e["dotacao"]
            if d not in grouped:
                grouped[d] = {
                    "segmento": seg_name,
                    "recurso": seg_res,
                    "dotacao": d,
                    "tipo": e["tipo"],
                    "valor": Decimal("0.00"),
                    "rubricas": [],
                }
            grouped[d]["valor"] += to_dec(e["valor"])
            grouped[d]["rubricas"].append({"descricao": e["descricao"], "valor": e["valor"]})

        ordered_keys = sorted(k for k in grouped if k != "OP EXTRA")
        if "OP EXTRA" in grouped:
            ordered_keys.append("OP EXTRA")
        for k in ordered_keys:
            item = grouped[k]
            por_segmento.append({
                "segmento": item["segmento"],
                "recurso": item["recurso"],
                "dotacao": item["dotacao"],
                "tipo": item["tipo"],
                "valor": float(item["valor"]),
                "rubricas": item["rubricas"],
            })

    centros_custo = [
        {
            "nome": cc_map[k]["nome"],
            "recurso": " / ".join(sorted(cc_map[k]["recursos"])) if cc_map[k]["recursos"] else "Não informado",
            "recursos": sorted(cc_map[k]["recursos"]),
            "dotacoes": sorted(cc_map[k]["dotacoes"]),
            "segmentos": cc_map[k]["segmentos"],
            "regimes_detectados": sorted(cc_map[k]["regimes_detectados"]),
        }
        for k in cc_order
    ]

    total_dotacoes = sum(to_dec(d["valor"]) for d in dotacoes)
    total_geral = total_dotacoes + op_extra_total

    return {
        "filename": filename,
        "sheets": sheets,
        "active_sheet": target_sheet,
        "title": title,
        "stats": {
            "total_segments": len(segments),
            "active_segments": len(segments) - len(empty_segments),
            "empty_segments": len(empty_segments),
            "dotacao_count": len(dotacoes),
            "entries_count": len(all_entries),
            "budget_entries_count": len(all_entries) - len(op_extra_items),
            "op_extra_count": len(op_extra_items),
            "total_dotacoes": float(total_dotacoes),
            "total_op_extra": float(op_extra_total),
            "total_geral": float(total_geral),
            "total_conciliacao": float(total_conciliacao),
            "conciliacao_segments": conciliacao_segments,
        },
        "alerts": alerts,
        "dotacoes": dotacoes,
        "op_extra": {
            "qtd": len(op_extra_items),
            "valor": float(op_extra_total),
            "itens": op_extra_items,
        },
        "por_segmento": por_segmento,
        "centros_custo": centros_custo,
        "detalhamento": all_entries,
        "segmentos_zerados": empty_segments,
    }


def _natural_dot_key(code: str) -> tuple[tuple[int, Any], ...]:
    """Chave de ordenação natural para códigos de dotação (ex.: 288, 289, 326, 101/1540)."""
    parts = re.split(r"(\d+)", str(code or ""))
    return tuple((0, int(p)) if p.isdigit() else (1, p.upper()) for p in parts if p)


def build_export_workbook(
    analysis: dict[str, Any],
    saldos: dict[str, float | None] | None = None,
    encargos: dict[str, dict[str, float | None]] | None = None,
    encargos_lancamentos: list[dict[str, Any]] | None = None,
) -> bytes:
    """Gera a planilha Excel consolidada com abas e fórmulas dinâmicas."""
    saldos = saldos or {}
    encargos = encargos or {}
    use_encargos_sheet = isinstance(encargos_lancamentos, list) and len(encargos_lancamentos) > 0
    wb = openpyxl.Workbook()
    wb.calculation.fullCalcOnLoad = True

    font_name = "Calibri"
    title_font = Font(name=font_name, size=13, bold=True, color="FFFFFF")
    subtitle_font = Font(name=font_name, size=10, italic=True, color="333333")
    header_font = Font(name=font_name, size=10, bold=True, color="FFFFFF")
    data_font = Font(name=font_name, size=10, color="000000")
    total_font = Font(name=font_name, size=10, bold=True, color="000000")
    muted_italic_font = Font(name=font_name, size=10, italic=True, color="595959")

    navy_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
    subtitle_fill = PatternFill(start_color="EDF2F8", end_color="EDF2F8", fill_type="solid")
    zebra_fill = PatternFill(start_color="F7FAFC", end_color="F7FAFC", fill_type="solid")
    white_fill = PatternFill(start_color="FFFFFF", end_color="FFFFFF", fill_type="solid")
    editable_fill = PatternFill(start_color="FFF9DB", end_color="FFF9DB", fill_type="solid")
    total_fill = PatternFill(start_color="D9E1F2", end_color="D9E1F2", fill_type="solid")
    op_extra_fill = PatternFill(start_color="F2F2F2", end_color="F2F2F2", fill_type="solid")

    red_cf_fill = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
    red_cf_font = Font(name=font_name, size=10, bold=True, color="9C0006")
    green_cf_fill = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
    green_cf_font = Font(name=font_name, size=10, bold=True, color="006100")

    thin_gray = Side(style="thin", color="D9D9D9")
    thin_dark = Side(style="thin", color="1F4E78")
    double_dark = Side(style="double", color="1F4E78")

    cell_border = Border(left=thin_gray, right=thin_gray, top=thin_gray, bottom=thin_gray)
    header_border = Border(left=thin_gray, right=thin_gray, top=thin_dark, bottom=thin_dark)
    total_border = Border(left=thin_gray, right=thin_gray, top=thin_dark, bottom=double_dark)

    fmt_curr = 'R$ #,##0.00;[Red]-R$ #,##0.00;"-"'
    fmt_int = '#,##0;-#,##0;"-"'

    align_left = Alignment(horizontal="left", vertical="center")
    align_center = Alignment(horizontal="center", vertical="center")
    align_right = Alignment(horizontal="right", vertical="center")
    align_header = Alignment(horizontal="center", vertical="center", wrap_text=True)

    def style_banner(ws: Any, max_col: int, title_text: str, subtitle_text: str) -> None:
        last_col_letter = get_column_letter(max_col)
        ws.merge_cells(f"A1:{last_col_letter}1")
        ws.merge_cells(f"A2:{last_col_letter}2")
        ws["A1"] = title_text
        ws["A1"].font = title_font
        ws["A1"].fill = navy_fill
        ws["A1"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
        ws.row_dimensions[1].height = 28

        ws["A2"] = subtitle_text
        ws["A2"].font = subtitle_font
        ws["A2"].fill = subtitle_fill
        ws["A2"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
        ws.row_dimensions[2].height = 20
        ws.row_dimensions[3].height = 8

    def configure_view(ws: Any) -> None:
        ws.views.sheetView[0].showGridLines = True
        ws.freeze_panes = "A5"
        ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE
        ws.page_setup.paperSize = ws.PAPERSIZE_A4
        ws.sheet_properties.pageSetUpPr.fitToPage = True
        ws.page_setup.fitToWidth = 1
        ws.page_setup.fitToHeight = 0

    def autofit(ws: Any, min_widths: dict[int, int]) -> None:
        for col_idx in range(1, ws.max_column + 1):
            col_letter = get_column_letter(col_idx)
            max_len = min_widths.get(col_idx, 12)
            for r in range(4, ws.max_row + 1):
                cell = ws.cell(r, col_idx)
                if any(cell.coordinate in m and m.min_col != m.max_col for m in ws.merged_cells.ranges):
                    continue
                val = cell.value
                if val is None:
                    continue
                s = str(val)
                if s.startswith("="):
                    length = 19 if cell.number_format == fmt_curr else (12 if cell.number_format == fmt_int else 18)
                elif cell.number_format == fmt_curr and isinstance(val, (int, float)):
                    length = len(f"R$ {abs(val):,.2f}") + 2
                else:
                    length = len(s)
                if length > max_len:
                    max_len = length
            ws.column_dimensions[col_letter].width = min(max_len + 4, 60)

    title_base = analysis.get("title") or "RESUMO POR DOTAÇÃO/FONTE"
    source_name = analysis.get("filename") or "planilha de contabilização"
    detalhamento = analysis.get("detalhamento", [])
    por_segmento = analysis.get("por_segmento", [])
    has_op_extra = analysis.get("op_extra", {}).get("qtd", 0) > 0

    dotacoes_map = {d["dotacao"]: d for d in analysis.get("dotacoes", [])}
    if use_encargos_sheet:
        for item in encargos_lancamentos:
            dot_s = str(item.get("dotacao") or "").strip()
            val = item.get("valor")
            if dot_s and val is not None and val != "" and to_dec(val) != Decimal("0.00"):
                if dot_s not in dotacoes_map:
                    dotacoes_map[dot_s] = {
                        "dotacao": dot_s,
                        "qtd": 0,
                        "valor": 0.0,
                        "recursos": [],
                        "segmentos": [],
                    }
    dotacoes = [dotacoes_map[k] for k in sorted(dotacoes_map.keys(), key=_natural_dot_key)]

    # --- Aba 3: Detalhamento ---
    ws_det = wb.create_sheet(title="Detalhamento")
    style_banner(
        ws_det,
        7,
        f"DETALHAMENTO DOS LANÇAMENTOS - {title_base}",
        f"Base analítica extraída de {source_name} (somente itens com dotação ou OP EXTRA)",
    )
    det_headers = ["SEGMENTO", "RECURSO", "DESCRIÇÃO (RUBRICA)", "DOTAÇÃO/FONTE", "TIPO", "VALOR (R$)", "LINHA ORIGEM"]
    ws_det.row_dimensions[4].height = 24
    for col_idx, h in enumerate(det_headers, 1):
        c = ws_det.cell(4, col_idx, h)
        c.font = header_font
        c.fill = navy_fill
        c.alignment = align_header
        c.border = header_border

    det_start = 5
    for i, e in enumerate(detalhamento):
        r = det_start + i
        ws_det.row_dimensions[r].height = 19
        fill = zebra_fill if i % 2 == 1 else white_fill
        vals = [
            e["segmento"],
            e["recurso"],
            e["descricao"],
            e["dotacao"],
            e["tipo"],
            float(to_dec(e["valor"])),
            int(e["linha_origem"]),
        ]
        for col_idx, v in enumerate(vals, 1):
            c = ws_det.cell(r, col_idx, v)
            c.font = data_font
            c.fill = fill
            c.border = cell_border
            if col_idx in (1, 2, 3):
                c.alignment = align_left
            elif col_idx in (4, 5, 7):
                c.alignment = align_center
                if col_idx == 7:
                    c.number_format = fmt_int
            elif col_idx == 6:
                c.alignment = align_right
                c.number_format = fmt_curr

    det_end = max(det_start, det_start + len(detalhamento) - 1)
    det_tot_row = det_end + 1
    ws_det.row_dimensions[det_tot_row].height = 22
    for col_idx in range(1, 8):
        c = ws_det.cell(det_tot_row, col_idx)
        c.font = total_font
        c.fill = total_fill
        c.border = total_border
    ws_det.cell(det_tot_row, 1, "TOTAL GERAL").alignment = align_left
    c_det_tot = ws_det.cell(det_tot_row, 6, f"=SUBTOTAL(9,F{det_start}:F{det_end})" if detalhamento else 0)
    c_det_tot.alignment = align_right
    c_det_tot.number_format = fmt_curr
    if detalhamento:
        ws_det.auto_filter.ref = f"A4:G{det_end}"
    configure_view(ws_det)

    # --- Aba: Encargos (INSS e IPREM) ---
    ws_enc = None
    enc_start = 5
    enc_end = 5
    if use_encargos_sheet:
        ws_enc = wb.create_sheet(title="Encargos (INSS e IPREM)")
        style_banner(
            ws_enc,
            6,
            f"LANÇAMENTOS DE ENCARGOS (INSS E IPREM) - {title_base}",
            "IPREM por Centro de Custo e INSS por Centro de Custo e Regime com dotações informadas manualmente (contabilizados no Resumo por Dotação)",
        )
        enc_headers = [
            "TIPO",
            "CENTRO DE CUSTO",
            "RECURSO",
            "REGIME",
            "DOTAÇÃO/FONTE",
            "VALOR (R$)",
        ]
        ws_enc.row_dimensions[4].height = 24
        for col_idx, h in enumerate(enc_headers, 1):
            c = ws_enc.cell(4, col_idx, h)
            c.font = header_font
            c.fill = navy_fill
            c.alignment = align_header
            c.border = header_border

        for i, item in enumerate(encargos_lancamentos):
            r = enc_start + i
            ws_enc.row_dimensions[r].height = 19
            fill = zebra_fill if i % 2 == 1 else white_fill
            tipo_s = str(item.get("tipo") or "").strip().upper()
            cc_s = str(item.get("centro_custo") or "").strip()
            rec_s = str(item.get("recurso") or "").strip()
            reg_s = str(item.get("regime") or "").strip() or "—"
            dot_s = str(item.get("dotacao") or "").strip()
            val = item.get("valor")
            val_num = float(to_dec(val)) if val is not None and val != "" else None

            c1 = ws_enc.cell(r, 1, tipo_s)
            c1.font = data_font
            c1.fill = fill
            c1.alignment = align_center
            c1.border = cell_border

            c2 = ws_enc.cell(r, 2, cc_s)
            c2.font = data_font
            c2.fill = fill
            c2.alignment = align_left
            c2.border = cell_border

            c3 = ws_enc.cell(r, 3, rec_s)
            c3.font = data_font
            c3.fill = fill
            c3.alignment = align_left
            c3.border = cell_border

            c4 = ws_enc.cell(r, 4, reg_s)
            c4.font = data_font
            c4.fill = fill
            c4.alignment = align_center
            c4.border = cell_border

            c5 = ws_enc.cell(r, 5, dot_s or None)
            c5.font = data_font
            c5.fill = editable_fill
            c5.alignment = align_center
            c5.number_format = "@"
            c5.border = cell_border

            c6 = ws_enc.cell(r, 6, val_num)
            c6.font = data_font
            c6.fill = editable_fill
            c6.alignment = align_right
            c6.number_format = fmt_curr
            c6.border = cell_border

        enc_end = max(enc_start, enc_start + len(encargos_lancamentos) - 1)
        enc_tot_row = enc_end + 1
        ws_enc.row_dimensions[enc_tot_row].height = 22
        for col_idx in range(1, 7):
            c = ws_enc.cell(enc_tot_row, col_idx)
            c.font = total_font
            c.fill = total_fill
            c.border = total_border
        ws_enc.cell(enc_tot_row, 1, "TOTAL ENCARGOS").alignment = align_left
        c_enc_tot = ws_enc.cell(enc_tot_row, 6, f"=SUBTOTAL(9,F{enc_start}:F{enc_end})")
        c_enc_tot.alignment = align_right
        c_enc_tot.number_format = fmt_curr
        ws_enc.auto_filter.ref = f"A4:F{enc_end}"
        configure_view(ws_enc)

    # --- Aba 1: Resumo por Dotação ---
    ws_res = wb.active
    ws_res.title = "Resumo por Dotação"
    style_banner(
        ws_res,
        9,
        f"RESUMO POR DOTAÇÃO/FONTE - {title_base}",
        "Apuração de valores da folha e encargos manuais (INSS/IPREM) para conferência de saldo orçamentário",
    )
    res_headers = [
        "DOTAÇÃO/FONTE",
        "QTD. LANÇAMENTOS",
        "VALOR FOLHA (R$)",
        "INSS (R$)",
        "IPREM (R$)",
        "VALOR TOTAL (R$)",
        "SALDO ORÇAMENTÁRIO (R$)",
        "SALDO RESTANTE (R$)",
        "SITUAÇÃO",
    ]
    ws_res.row_dimensions[4].height = 28
    for col_idx, h in enumerate(res_headers, 1):
        c = ws_res.cell(4, col_idx, h)
        c.font = header_font
        c.fill = navy_fill
        c.alignment = align_header
        c.border = header_border

    res_start = 5
    for i, d_item in enumerate(dotacoes):
        r = res_start + i
        dot = d_item["dotacao"]
        ws_res.row_dimensions[r].height = 20
        fill = zebra_fill if i % 2 == 1 else white_fill
        dot_enc = encargos.get(dot) if isinstance(encargos.get(dot), dict) else {}
        inss_val = dot_enc.get("inss")
        iprem_val = dot_enc.get("iprem")

        c1 = ws_res.cell(r, 1, dot)
        c1.font = data_font
        c1.fill = fill
        c1.alignment = align_center
        c1.number_format = "@"
        c1.border = cell_border

        c2 = ws_res.cell(r, 2, f"=COUNTIF('Detalhamento'!$D${det_start}:$D${det_end},A{r})" if detalhamento else 0)
        c2.font = data_font
        c2.fill = fill
        c2.alignment = align_center
        c2.number_format = fmt_int
        c2.border = cell_border

        c3 = ws_res.cell(
            r,
            3,
            f"=SUMIF('Detalhamento'!$D${det_start}:$D${det_end},A{r},'Detalhamento'!$F${det_start}:$F${det_end})"
            if detalhamento
            else 0,
        )
        c3.font = data_font
        c3.fill = fill
        c3.alignment = align_right
        c3.number_format = fmt_curr
        c3.border = cell_border

        if use_encargos_sheet:
            c4 = ws_res.cell(
                r,
                4,
                f"=SUMIFS('Encargos (INSS e IPREM)'!$F${enc_start}:$F${enc_end},'Encargos (INSS e IPREM)'!$A${enc_start}:$A${enc_end},\"INSS\",'Encargos (INSS e IPREM)'!$E${enc_start}:$E${enc_end},A{r})",
            )
            c4.fill = fill
        else:
            c4 = ws_res.cell(r, 4, float(to_dec(inss_val)) if inss_val is not None and inss_val != "" else None)
            c4.fill = editable_fill
        c4.font = data_font
        c4.alignment = align_right
        c4.number_format = fmt_curr
        c4.border = cell_border

        if use_encargos_sheet:
            c5 = ws_res.cell(
                r,
                5,
                f"=SUMIFS('Encargos (INSS e IPREM)'!$F${enc_start}:$F${enc_end},'Encargos (INSS e IPREM)'!$A${enc_start}:$A${enc_end},\"IPREM\",'Encargos (INSS e IPREM)'!$E${enc_start}:$E${enc_end},A{r})",
            )
            c5.fill = fill
        else:
            c5 = ws_res.cell(r, 5, float(to_dec(iprem_val)) if iprem_val is not None and iprem_val != "" else None)
            c5.fill = editable_fill
        c5.font = data_font
        c5.alignment = align_right
        c5.number_format = fmt_curr
        c5.border = cell_border

        c6 = ws_res.cell(r, 6, f"=SUM(C{r}:E{r})")
        c6.font = data_font
        c6.fill = fill
        c6.alignment = align_right
        c6.number_format = fmt_curr
        c6.border = cell_border

        saldo_val = saldos.get(dot)
        c7 = ws_res.cell(r, 7, float(to_dec(saldo_val)) if saldo_val is not None and saldo_val != "" else None)
        c7.font = data_font
        c7.fill = editable_fill
        c7.alignment = align_right
        c7.number_format = fmt_curr
        c7.border = cell_border

        c8 = ws_res.cell(r, 8, f'=IF(G{r}="","",G{r}-F{r})')
        c8.font = data_font
        c8.fill = fill
        c8.alignment = align_right
        c8.number_format = fmt_curr
        c8.border = cell_border

        c9 = ws_res.cell(r, 9, f'=IF(G{r}="","Informar saldo",IF(H{r}>=0,"Saldo suficiente","Saldo insuficiente"))')
        c9.font = data_font
        c9.fill = fill
        c9.alignment = align_center
        c9.border = cell_border

    res_end = max(res_start, res_start + len(dotacoes) - 1)
    res_tot_row = res_end + 1
    ws_res.row_dimensions[res_tot_row].height = 22
    for col_idx in range(1, 10):
        c = ws_res.cell(res_tot_row, col_idx)
        c.font = total_font
        c.fill = total_fill
        c.border = total_border

    ws_res.cell(res_tot_row, 1, "TOTAL DOTAÇÕES ORÇAMENTÁRIAS").alignment = align_left
    c_t2 = ws_res.cell(res_tot_row, 2, f"=SUM(B{res_start}:B{res_end})" if dotacoes else 0)
    c_t2.alignment = align_center
    c_t2.number_format = fmt_int
    c_t3 = ws_res.cell(res_tot_row, 3, f"=SUM(C{res_start}:C{res_end})" if dotacoes else 0)
    c_t3.alignment = align_right
    c_t3.number_format = fmt_curr
    c_t4 = ws_res.cell(res_tot_row, 4, f"=SUM(D{res_start}:D{res_end})" if dotacoes else 0)
    c_t4.alignment = align_right
    c_t4.number_format = fmt_curr
    c_t5 = ws_res.cell(res_tot_row, 5, f"=SUM(E{res_start}:E{res_end})" if dotacoes else 0)
    c_t5.alignment = align_right
    c_t5.number_format = fmt_curr
    c_t6 = ws_res.cell(res_tot_row, 6, f"=SUM(F{res_start}:F{res_end})" if dotacoes else 0)
    c_t6.alignment = align_right
    c_t6.number_format = fmt_curr
    c_t7 = ws_res.cell(res_tot_row, 7, f'=IF(COUNT(G{res_start}:G{res_end})=0,"",SUM(G{res_start}:G{res_end}))')
    c_t7.alignment = align_right
    c_t7.number_format = fmt_curr
    c_t8 = ws_res.cell(res_tot_row, 8, f'=IF(COUNT(G{res_start}:G{res_end})=0,"",G{res_tot_row}-F{res_tot_row})')
    c_t8.alignment = align_right
    c_t8.number_format = fmt_curr

    if has_op_extra:
        ws_res.row_dimensions[res_tot_row + 1].height = 10
        op_row = res_tot_row + 2
        ws_res.row_dimensions[op_row].height = 20
        for col_idx in range(1, 10):
            c = ws_res.cell(op_row, col_idx)
            c.font = data_font
            c.fill = op_extra_fill
            c.border = cell_border
        ws_res.cell(op_row, 1, "OP EXTRA (Extraorçamentário)").alignment = align_left
        c_op2 = ws_res.cell(op_row, 2, f'=COUNTIF(\'Detalhamento\'!$D${det_start}:$D${det_end},"OP EXTRA")')
        c_op2.alignment = align_center
        c_op2.number_format = fmt_int
        c_op3 = ws_res.cell(
            op_row,
            3,
            f'=SUMIF(\'Detalhamento\'!$D${det_start}:$D${det_end},"OP EXTRA",\'Detalhamento\'!$F${det_start}:$F${det_end})',
        )
        c_op3.alignment = align_right
        c_op3.number_format = fmt_curr
        c_op4 = ws_res.cell(op_row, 4, None)
        c_op4.alignment = align_right
        c_op4.number_format = fmt_curr
        c_op5 = ws_res.cell(op_row, 5, None)
        c_op5.alignment = align_right
        c_op5.number_format = fmt_curr
        c_op6 = ws_res.cell(op_row, 6, f"=C{op_row}")
        c_op6.alignment = align_right
        c_op6.number_format = fmt_curr
        ws_res.merge_cells(f"G{op_row}:I{op_row}")
        c_op_note = ws_res.cell(op_row, 7, "Não consome dotação")
        c_op_note.font = muted_italic_font
        c_op_note.alignment = align_center

        gt_row = op_row + 1
        ws_res.row_dimensions[gt_row].height = 22
        for col_idx in range(1, 10):
            c = ws_res.cell(gt_row, col_idx)
            c.font = total_font
            c.fill = total_fill
            c.border = total_border
        ws_res.cell(gt_row, 1, "TOTAL GERAL (Dotações + OP EXTRA)").alignment = align_left
        c_gt2 = ws_res.cell(gt_row, 2, f"=B{res_tot_row}+B{op_row}")
        c_gt2.alignment = align_center
        c_gt2.number_format = fmt_int
        c_gt3 = ws_res.cell(gt_row, 3, f"=C{res_tot_row}+C{op_row}")
        c_gt3.alignment = align_right
        c_gt3.number_format = fmt_curr
        c_gt4 = ws_res.cell(gt_row, 4, f"=D{res_tot_row}")
        c_gt4.alignment = align_right
        c_gt4.number_format = fmt_curr
        c_gt5 = ws_res.cell(gt_row, 5, f"=E{res_tot_row}")
        c_gt5.alignment = align_right
        c_gt5.number_format = fmt_curr
        c_gt6 = ws_res.cell(gt_row, 6, f"=F{res_tot_row}+F{op_row}")
        c_gt6.alignment = align_right
        c_gt6.number_format = fmt_curr

    sup_anchor = gt_row if has_op_extra else res_tot_row
    ws_res.row_dimensions[sup_anchor + 1].height = 10
    sup_row = sup_anchor + 2
    ws_res.row_dimensions[sup_row].height = 24
    for col_idx in range(1, 10):
        c = ws_res.cell(sup_row, col_idx)
        c.font = total_font
        c.fill = subtitle_fill
        c.border = total_border
    ws_res.merge_cells(f"A{sup_row}:G{sup_row}")
    ws_res.cell(sup_row, 1, "TOTAL A SER SUPLEMENTADO (Soma dos valores com saldo insuficiente)").alignment = align_left
    c_sup8 = ws_res.cell(
        sup_row,
        8,
        f'=IF(COUNT(G{res_start}:G{res_end})=0,"",ABS(SUMIF(H{res_start}:H{res_end},"<0")))'
        if dotacoes
        else 0,
    )
    c_sup8.alignment = align_right
    c_sup8.number_format = fmt_curr
    c_sup9 = ws_res.cell(
        sup_row,
        9,
        (
            f'=IF(COUNT(G{res_start}:G{res_end})=0,"Informar saldo",'
            f'IF(COUNTIF(H{res_start}:H{res_end},"<0")=0,"Nenhuma insuficiência",'
            f'COUNTIF(H{res_start}:H{res_end},"<0")&IF(COUNTIF(H{res_start}:H{res_end},"<0")=1," dotação insuficiente"," dotações insuficientes")))'
        )
        if dotacoes
        else "Nenhuma insuficiência",
    )
    c_sup9.alignment = align_center

    if dotacoes:
        ws_res.conditional_formatting.add(
            f"H{res_start}:H{res_end}",
            CellIsRule(operator="lessThan", formula=["0"], fill=red_cf_fill, font=red_cf_font),
        )
        ws_res.conditional_formatting.add(
            f"H{res_start}:H{res_end}",
            CellIsRule(operator="greaterThanOrEqual", formula=["0"], fill=green_cf_fill, font=green_cf_font),
        )
        ws_res.conditional_formatting.add(
            f"I{res_start}:I{res_end}",
            CellIsRule(operator="equal", formula=['"Saldo insuficiente"'], fill=red_cf_fill, font=red_cf_font),
        )
        ws_res.conditional_formatting.add(
            f"I{res_start}:I{res_end}",
            CellIsRule(operator="equal", formula=['"Saldo suficiente"'], fill=green_cf_fill, font=green_cf_font),
        )
        ws_res.conditional_formatting.add(
            f"H{sup_row}:I{sup_row}",
            FormulaRule(formula=[f"AND(ISNUMBER($H${sup_row}),$H${sup_row}>0)"], fill=red_cf_fill, font=red_cf_font),
        )
        ws_res.conditional_formatting.add(
            f"H{sup_row}:I{sup_row}",
            FormulaRule(formula=[f"AND(ISNUMBER($H${sup_row}),$H${sup_row}=0)"], fill=green_cf_fill, font=green_cf_font),
        )
        ws_res.auto_filter.ref = f"A4:I{res_end}"
    configure_view(ws_res)

    # --- Aba 2: Por Segmento e Dotação ---
    ws_seg = wb.create_sheet(title="Por Segmento e Dotação")
    wb._sheets = [ws_res, ws_enc, ws_seg, ws_det] if ws_enc is not None else [ws_res, ws_seg, ws_det]

    style_banner(
        ws_seg,
        5,
        f"VALORES POR SEGMENTO E DOTAÇÃO/FONTE - {title_base}",
        "Consolidado por segmento, recurso e dotação (exclui lançamentos marcados como NÃO EMPENHAR)",
    )
    seg_headers = ["SEGMENTO", "RECURSO", "DOTAÇÃO/FONTE", "TIPO", "VALOR TOTAL (R$)"]
    ws_seg.row_dimensions[4].height = 24
    for col_idx, h in enumerate(seg_headers, 1):
        c = ws_seg.cell(4, col_idx, h)
        c.font = header_font
        c.fill = navy_fill
        c.alignment = align_header
        c.border = header_border

    seg_start = 5
    for i, g in enumerate(por_segmento):
        r = seg_start + i
        ws_seg.row_dimensions[r].height = 19
        fill = zebra_fill if i % 2 == 1 else white_fill

        c1 = ws_seg.cell(r, 1, g["segmento"])
        c1.font = data_font
        c1.fill = fill
        c1.alignment = align_left
        c1.border = cell_border

        c2 = ws_seg.cell(r, 2, g["recurso"])
        c2.font = data_font
        c2.fill = fill
        c2.alignment = align_left
        c2.border = cell_border

        c3 = ws_seg.cell(r, 3, g["dotacao"])
        c3.font = data_font
        c3.fill = fill
        c3.alignment = align_center
        c3.border = cell_border

        c4 = ws_seg.cell(r, 4, g["tipo"])
        c4.font = data_font
        c4.fill = fill
        c4.alignment = align_center
        c4.border = cell_border

        c5 = ws_seg.cell(
            r,
            5,
            f"=SUMIFS('Detalhamento'!$F${det_start}:$F${det_end},'Detalhamento'!$A${det_start}:$A${det_end},A{r},'Detalhamento'!$D${det_start}:$D${det_end},C{r})",
        )
        c5.font = data_font
        c5.fill = fill
        c5.alignment = align_right
        c5.number_format = fmt_curr
        c5.border = cell_border

    seg_end = max(seg_start, seg_start + len(por_segmento) - 1)
    seg_tot_row = seg_end + 1
    ws_seg.row_dimensions[seg_tot_row].height = 22
    for col_idx in range(1, 6):
        c = ws_seg.cell(seg_tot_row, col_idx)
        c.font = total_font
        c.fill = total_fill
        c.border = total_border
    ws_seg.cell(seg_tot_row, 1, "TOTAL GERAL").alignment = align_left
    c_seg_tot = ws_seg.cell(seg_tot_row, 5, f"=SUBTOTAL(9,E{seg_start}:E{seg_end})" if por_segmento else 0)
    c_seg_tot.alignment = align_right
    c_seg_tot.number_format = fmt_curr
    if por_segmento:
        ws_seg.auto_filter.ref = f"A4:E{seg_end}"
    configure_view(ws_seg)

    autofit(ws_res, {1: 34, 2: 18, 3: 20, 4: 18, 5: 18, 6: 20, 7: 24, 8: 22, 9: 24})
    if ws_enc is not None:
        autofit(ws_enc, {1: 12, 2: 38, 3: 20, 4: 24, 5: 20, 6: 18})
    autofit(ws_seg, {1: 42, 2: 20, 3: 20, 4: 22, 5: 20})
    autofit(ws_det, {1: 42, 2: 20, 3: 34, 4: 20, 5: 22, 6: 18, 7: 14})

    out = io.BytesIO()
    wb.save(out)
    return out.getvalue()
