(() => {
  const STORAGE_KEY = "smed_dotacoes_saldos_v1";
  const RESOURCES = ["25%", "FUNDEB", "EXTRA 25%"];
  const IPREM_ROWS_STORAGE_KEY = "smed_iprem_rows_v4";
  const INSS_ROWS_STORAGE_KEY = "smed_inss_rows_v4";
  const VALORES_STORAGE_KEY = "smed_encargos_valores_v4";

  const DEFAULT_IPREM_ROWS = [
    { id: "iprem_def_1", centro_custo: "OUTROS SMED", recursos: { "25%": "NAO_USAR", "FUNDEB": "NAO_USAR", "EXTRA 25%": "700" } },
    { id: "iprem_def_2", centro_custo: "ED. ESPECIAL 30%", recursos: { "25%": "476", "FUNDEB": "600", "EXTRA 25%": null } },
    { id: "iprem_def_3", centro_custo: "ED. ESPECIAL 70%", recursos: { "25%": "476", "FUNDEB": "602", "EXTRA 25%": null } },
    { id: "iprem_def_4", centro_custo: "E.I. CRECHE 30%", recursos: { "25%": "378", "FUNDEB": "555", "EXTRA 25%": null } },
    { id: "iprem_def_5", centro_custo: "E.I. CRECHE 70%", recursos: { "25%": "378", "FUNDEB": "557", "EXTRA 25%": null } },
    { id: "iprem_def_6", centro_custo: "E.I. PRE ESCOLA 30%", recursos: { "25%": "378", "FUNDEB": "555", "EXTRA 25%": null } },
    { id: "iprem_def_7", centro_custo: "E.I. PRE ESCOLA 70%", recursos: { "25%": "378", "FUNDEB": "557", "EXTRA 25%": null } },
    { id: "iprem_def_8", centro_custo: "EJA 30%", recursos: { "25%": "427", "FUNDEB": "579", "EXTRA 25%": null } },
    { id: "iprem_def_9", centro_custo: "EJA 70%", recursos: { "25%": "427", "FUNDEB": "581", "EXTRA 25%": null } },
    { id: "iprem_def_10", centro_custo: "ENS. FUNDAM. 30%", recursos: { "25%": "329", "FUNDEB": "534", "EXTRA 25%": null } },
    { id: "iprem_def_11", centro_custo: "ENS. FUNDAM. 70%", recursos: { "25%": "329", "FUNDEB": "536", "EXTRA 25%": null } },
    { id: "iprem_def_12", centro_custo: "REST. SMED 30%", recursos: { "25%": "291", "FUNDEB": "523", "EXTRA 25%": null } },
  ];

  const DEFAULT_INSS_ROWS = [
    { id: "inss_def_1", centro_custo: "OUTROS SMED", regime: "Contratados", recursos: { "25%": "NAO_USAR", "FUNDEB": "NAO_USAR", "EXTRA 25%": "697" } },
    { id: "inss_def_2", centro_custo: "OUTROS SMED", regime: "Comissionados", recursos: { "25%": "NAO_USAR", "FUNDEB": "NAO_USAR", "EXTRA 25%": "698" } },
    { id: "inss_def_3", centro_custo: "OUTROS SMED", regime: "Agente Político", recursos: { "25%": "NAO_USAR", "FUNDEB": "NAO_USAR", "EXTRA 25%": "698" } },
    { id: "inss_def_4", centro_custo: "ED. ESPECIAL 30%", regime: "", recursos: { "25%": "473", "FUNDEB": "603", "EXTRA 25%": null } },
    { id: "inss_def_5", centro_custo: "ED. ESPECIAL 70%", regime: "", recursos: { "25%": "473", "FUNDEB": "605", "EXTRA 25%": null } },
    { id: "inss_def_6", centro_custo: "E.I. CRECHE 30%", regime: "", recursos: { "25%": "375", "FUNDEB": "558", "EXTRA 25%": null } },
    { id: "inss_def_7", centro_custo: "E.I. CRECHE 70%", regime: "", recursos: { "25%": "375", "FUNDEB": "560", "EXTRA 25%": null } },
    { id: "inss_def_8", centro_custo: "E.I. PRE ESCOLA 30%", regime: "", recursos: { "25%": "375", "FUNDEB": "558", "EXTRA 25%": null } },
    { id: "inss_def_9", centro_custo: "E.I. PRE ESCOLA 70%", regime: "", recursos: { "25%": "375", "FUNDEB": "560", "EXTRA 25%": null } },
    { id: "inss_def_10", centro_custo: "EJA 30%", regime: "", recursos: { "25%": "424", "FUNDEB": "582", "EXTRA 25%": null } },
    { id: "inss_def_11", centro_custo: "EJA 70%", regime: "", recursos: { "25%": "424", "FUNDEB": "584", "EXTRA 25%": null } },
    { id: "inss_def_12", centro_custo: "ENS. FUNDAM. 30%", regime: "", recursos: { "25%": "326", "FUNDEB": "537", "EXTRA 25%": null } },
    { id: "inss_def_13", centro_custo: "ENS. FUNDAM. 70%", regime: "Contratados", recursos: { "25%": "326", "FUNDEB": "539", "EXTRA 25%": null } },
    { id: "inss_def_14", centro_custo: "ENS. FUNDAM. 70%", regime: "Comissionados", recursos: { "25%": "327", "FUNDEB": "540", "EXTRA 25%": null } },
    { id: "inss_def_15", centro_custo: "REST. SMED 30%", regime: "Contratados", recursos: { "25%": "288", "FUNDEB": "524", "EXTRA 25%": null } },
    { id: "inss_def_16", centro_custo: "REST. SMED 30%", regime: "Comissionados", recursos: { "25%": "289", "FUNDEB": "525", "EXTRA 25%": null } },
  ];

  let currentFile = null;
  let currentAnalysis = null;
  let saldosMap = loadJsonStorage(STORAGE_KEY, {});
  let ipremRows = loadIpremRows();
  let inssRows = loadInssRows();
  let valoresState = loadStructuredMap(VALORES_STORAGE_KEY);

  const el = {
    loginSection: document.getElementById("loginSection"),
    loginForm: document.getElementById("loginForm"),
    loginPassword: document.getElementById("loginPassword"),
    loginError: document.getElementById("loginError"),
    btnLogout: document.getElementById("btnLogout"),
    uploadSection: document.getElementById("uploadSection"),
    dropzone: document.getElementById("dropzone"),
    fileInput: document.getElementById("fileInput"),
    uploadError: document.getElementById("uploadError"),
    workspace: document.getElementById("workspace"),
    topbarActions: document.getElementById("topbarActions"),
    btnNewFile: document.getElementById("btnNewFile"),
    btnCopySummary: document.getElementById("btnCopySummary"),
    btnExportXlsx: document.getElementById("btnExportXlsx"),
    metaFilename: document.getElementById("metaFilename"),
    metaTitle: document.getElementById("metaTitle"),
    metaSubtitle: document.getElementById("metaSubtitle"),
    sheetSelectorWrap: document.getElementById("sheetSelectorWrap"),
    sheetSelector: document.getElementById("sheetSelector"),
    alertsContainer: document.getElementById("alertsContainer"),
    kpiTotalDotacoes: document.getElementById("kpiTotalDotacoes"),
    kpiDotacoesCount: document.getElementById("kpiDotacoesCount"),
    kpiOpExtraCard: document.getElementById("kpiOpExtraCard"),
    kpiTotalOpExtra: document.getElementById("kpiTotalOpExtra"),
    kpiOpExtraCount: document.getElementById("kpiOpExtraCount"),
    kpiTotalGeral: document.getElementById("kpiTotalGeral"),
    kpiConciliacao: document.getElementById("kpiConciliacao"),
    kpiStatusResumo: document.getElementById("kpiStatusResumo"),
    kpiInsuficientes: document.getElementById("kpiInsuficientes"),
    kpiSuplementarCard: document.getElementById("kpiSuplementarCard"),
    kpiValorSuplementar: document.getElementById("kpiValorSuplementar"),
    kpiSuplementarSub: document.getElementById("kpiSuplementarSub"),
    resumoEncargosAlert: document.getElementById("resumoEncargosAlert"),
    searchResumo: document.getElementById("searchResumo"),
    filterSituacao: document.getElementById("filterSituacao"),
    btnGoEncargos: document.getElementById("btnGoEncargos"),
    btnClearSaldos: document.getElementById("btnClearSaldos"),
    tbodyResumo: document.getElementById("tbodyResumo"),
    tfootResumo: document.getElementById("tfootResumo"),
    ipremDotacoesDatalist: document.getElementById("ipremDotacoesDatalist"),
    inssDotacoesDatalist: document.getElementById("inssDotacoesDatalist"),
    encTotalIprem: document.getElementById("encTotalIprem"),
    encTotalInss: document.getElementById("encTotalInss"),
    encTotalContabilizado: document.getElementById("encTotalContabilizado"),
    encTotalPendenteWrap: document.getElementById("encTotalPendenteWrap"),
    encTotalPendente: document.getElementById("encTotalPendente"),
    btnClearEncargosValores: document.getElementById("btnClearEncargosValores"),
    btnResetEncargosPadrao: document.getElementById("btnResetEncargosPadrao"),
    encargosDotacoesPreview: document.getElementById("encargosDotacoesPreview"),
    encargosPreviewChips: document.getElementById("encargosPreviewChips"),
    btnBackResumo: document.getElementById("btnBackResumo"),
    encargosPendingAlert: document.getElementById("encargosPendingAlert"),
    searchIprem: document.getElementById("searchIprem"),
    newIpremCcInput: document.getElementById("newIpremCcInput"),
    newIpremDot25Input: document.getElementById("newIpremDot25Input"),
    newIpremDotFundebInput: document.getElementById("newIpremDotFundebInput"),
    newIpremDotExtraInput: document.getElementById("newIpremDotExtraInput"),
    btnAddIpremRow: document.getElementById("btnAddIpremRow"),
    tbodyIprem: document.getElementById("tbodyIprem"),
    tfootIprem: document.getElementById("tfootIprem"),
    newInssCcInput: document.getElementById("newInssCcInput"),
    newInssRegimeInput: document.getElementById("newInssRegimeInput"),
    newInssDot25Input: document.getElementById("newInssDot25Input"),
    newInssDotFundebInput: document.getElementById("newInssDotFundebInput"),
    newInssDotExtraInput: document.getElementById("newInssDotExtraInput"),
    btnAddInssRow: document.getElementById("btnAddInssRow"),
    searchInss: document.getElementById("searchInss"),
    filterInssRegime: document.getElementById("filterInssRegime"),
    tbodyInss: document.getElementById("tbodyInss"),
    tfootInss: document.getElementById("tfootInss"),
    searchSegmentos: document.getElementById("searchSegmentos"),
    filterRecurso: document.getElementById("filterRecurso"),
    segFilteredTotal: document.getElementById("segFilteredTotal"),
    tbodySegmentos: document.getElementById("tbodySegmentos"),
    searchDetalhamento: document.getElementById("searchDetalhamento"),
    filterTipoDet: document.getElementById("filterTipoDet"),
    detFilteredTotal: document.getElementById("detFilteredTotal"),
    tbodyDetalhamento: document.getElementById("tbodyDetalhamento"),
    tabBtnZerados: document.getElementById("tabBtnZerados"),
    tbodyZerados: document.getElementById("tbodyZerados"),
    toast: document.getElementById("toast"),
  };

  function loadJsonStorage(key, fallback) {
    try {
      const raw = localStorage.getItem(key);
      const parsed = raw ? JSON.parse(raw) : null;
      return parsed !== null && typeof parsed === "object" ? parsed : fallback;
    } catch {
      return fallback;
    }
  }

  function saveJsonStorage(key, value) {
    try {
      localStorage.setItem(key, JSON.stringify(value));
    } catch {
      // ignora erro de quota
    }
  }

  function saveSaldos() {
    saveJsonStorage(STORAGE_KEY, saldosMap);
  }

  function normalizeKey(text) {
    return String(text || "")
      .normalize("NFD")
      .replace(/[\u0300-\u036f]/g, "")
      .trim()
      .replace(/\s+/g, " ")
      .toUpperCase();
  }

  function makeRowId(prefix) {
    return `${prefix}_${Date.now().toString(36)}_${Math.random().toString(36).slice(2, 7)}`;
  }

  function cloneRows(rows) {
    return rows.map((r) => ({ ...r, recursos: { ...r.recursos } }));
  }

  function isActiveSlot(slotVal) {
    return slotVal !== null && slotVal !== undefined && slotVal !== "NAO_USAR";
  }

  function valKey(rowId, rec) {
    return `${rowId}::${rec}`;
  }

  function loadEncargoRows(storageKey, defaultRows, withRegime) {
    const raw = loadJsonStorage(storageKey, null);
    if (!Array.isArray(raw) || raw.length === 0) {
      return cloneRows(defaultRows);
    }
    const clean = [];
    for (let i = 0; i < raw.length; i++) {
      const r = raw[i];
      if (!r || typeof r !== "object") continue;
      const cc = String(r.centro_custo || "").trim();
      if (!cc || !r.recursos || typeof r.recursos !== "object") continue;
      const recursos = {};
      for (const rec of RESOURCES) {
        const slot = r.recursos[rec];
        if (slot === "NAO_USAR") {
          recursos[rec] = "NAO_USAR";
        } else if (slot === null || slot === undefined) {
          recursos[rec] = null;
        } else {
          recursos[rec] = String(slot).trim();
        }
      }
      const item = {
        id: String(r.id || `row_saved_${i}`),
        centro_custo: cc,
        recursos,
      };
      if (withRegime) {
        item.regime = String(r.regime || "").trim();
      }
      clean.push(item);
    }
    return clean.length > 0 ? clean : cloneRows(defaultRows);
  }

  function loadIpremRows() {
    return loadEncargoRows(IPREM_ROWS_STORAGE_KEY, DEFAULT_IPREM_ROWS, false);
  }

  function saveIpremRows() {
    saveJsonStorage(IPREM_ROWS_STORAGE_KEY, ipremRows);
  }

  function loadInssRows() {
    return loadEncargoRows(INSS_ROWS_STORAGE_KEY, DEFAULT_INSS_ROWS, true);
  }

  function saveInssRows() {
    saveJsonStorage(INSS_ROWS_STORAGE_KEY, inssRows);
  }

  function loadStructuredMap(key) {
    const raw = loadJsonStorage(key, {});
    return {
      iprem: raw && typeof raw.iprem === "object" && !Array.isArray(raw.iprem) ? raw.iprem : {},
      inss: raw && typeof raw.inss === "object" && !Array.isArray(raw.inss) ? raw.inss : {},
    };
  }

  function round2(n) {
    return Math.round((Number(n) || 0) * 100) / 100;
  }

  function getCellVal(bucket, rowId, rec) {
    const val = valoresState[bucket]?.[valKey(rowId, rec)];
    return typeof val === "number" && Number.isFinite(val) ? val : null;
  }

  function setCellVal(bucket, rowId, rec, val) {
    const k = valKey(rowId, rec);
    if (val === null || val === undefined) {
      delete valoresState[bucket][k];
    } else {
      valoresState[bucket][k] = val;
    }
    saveJsonStorage(VALORES_STORAGE_KEY, valoresState);
  }

  function clearRowVals(bucket, rowId) {
    for (const rec of RESOURCES) {
      delete valoresState[bucket][valKey(rowId, rec)];
    }
    saveJsonStorage(VALORES_STORAGE_KEY, valoresState);
  }

  function rowHasAnyValue(bucket, rowId) {
    return RESOURCES.some((rec) => {
      const v = getCellVal(bucket, rowId, rec);
      return v !== null && v !== 0;
    });
  }

  function fmtBRL(value) {
    const num = Number(value) || 0;
    const formatted = Math.abs(num).toLocaleString("pt-BR", {
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    });
    return num < 0 ? `-R$ ${formatted}` : `R$ ${formatted}`;
  }

  function fmtInputNumber(value) {
    if (value === null || value === undefined || Number.isNaN(value)) return "";
    return Number(value).toLocaleString("pt-BR", {
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    });
  }

  function parseCurrencyInput(str) {
    const cleaned = String(str || "").replace(/[R$\s]/g, "").trim();
    if (!cleaned) return null;
    // Aceita tanto 1.234,56 quanto 1234.56
    let normalized = cleaned;
    if (cleaned.includes(",") && cleaned.includes(".")) {
      normalized = cleaned.replace(/\./g, "").replace(",", ".");
    } else if (cleaned.includes(",")) {
      normalized = cleaned.replace(",", ".");
    }
    const n = Number(normalized);
    if (!Number.isFinite(n)) return null;
    return Math.round(n * 100) / 100;
  }

  function escapeHtml(text) {
    return String(text ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function showToast(msg) {
    el.toast.textContent = msg;
    el.toast.classList.add("show");
    clearTimeout(showToast._timer);
    showToast._timer = setTimeout(() => el.toast.classList.remove("show"), 2600);
  }

  function showUploadError(msg) {
    if (!msg) {
      el.uploadError.hidden = true;
      el.uploadError.textContent = "";
    } else {
      el.uploadError.hidden = false;
      el.uploadError.textContent = msg;
    }
  }

  function showLoginError(msg) {
    if (!msg) {
      el.loginError.hidden = true;
      el.loginError.textContent = "";
    } else {
      el.loginError.hidden = false;
      el.loginError.textContent = msg;
    }
  }

  function showLoginView(msg = "") {
    el.loginSection.hidden = false;
    el.uploadSection.hidden = true;
    el.workspace.hidden = true;
    el.topbarActions.hidden = true;
    el.btnLogout.hidden = true;
    showLoginError(msg);
    setTimeout(() => el.loginPassword.focus(), 50);
  }

  function showAuthenticatedView() {
    el.loginSection.hidden = true;
    el.btnLogout.hidden = false;
    showLoginError("");
    if (currentAnalysis) {
      el.uploadSection.hidden = true;
      el.workspace.hidden = false;
      el.topbarActions.hidden = false;
    } else {
      el.uploadSection.hidden = false;
      el.workspace.hidden = true;
      el.topbarActions.hidden = true;
    }
  }

  async function checkAuthStatus() {
    try {
      const res = await fetch("/api/auth/status");
      const data = await res.json();
      if (data.authenticated) {
        showAuthenticatedView();
      } else {
        showLoginView(
          data.configured === false
            ? "Senha de acesso (APP_PASSWORD) não configurada no arquivo .env."
            : ""
        );
      }
    } catch {
      showLoginView("Não foi possível verificar a sessão com o servidor.");
    }
  }

  async function analyzeFile(file, sheetName = null) {
    showUploadError("");
    currentFile = file;
    const url = sheetName ? `/api/analyze?sheet=${encodeURIComponent(sheetName)}` : "/api/analyze";
    try {
      const res = await fetch(url, {
        method: "POST",
        headers: {
          "X-Filename": encodeURIComponent(file.name),
          "Content-Type": "application/octet-stream",
        },
        body: file,
      });
      const data = await res.json();
      if (res.status === 401) {
        showLoginView("Sessão expirada. Informe a senha novamente.");
        return;
      }
      if (!res.ok) {
        throw new Error(data.error || "Falha ao processar a planilha.");
      }
      currentAnalysis = data;
      renderWorkspace();
    } catch (err) {
      showUploadError(err.message || "Erro ao enviar a planilha.");
    }
  }

  function renderWorkspace() {
    const a = currentAnalysis;
    el.uploadSection.hidden = true;
    el.workspace.hidden = false;
    el.topbarActions.hidden = false;

    el.metaFilename.textContent = a.filename || "planilha.xlsx";
    el.metaTitle.textContent = a.title;
    el.metaSubtitle.textContent =
      `${a.stats.active_segments} segmentos com movimentação` +
      (a.stats.empty_segments ? ` • ${a.stats.empty_segments} zerados` : "") +
      ` • ${a.stats.entries_count} lançamentos empenháveis`;

    if (a.sheets && a.sheets.length > 1) {
      el.sheetSelectorWrap.hidden = false;
      el.sheetSelector.innerHTML = a.sheets
        .map((s) => `<option value="${escapeHtml(s)}" ${s === a.active_sheet ? "selected" : ""}>${escapeHtml(s)}</option>`)
        .join("");
    } else {
      el.sheetSelectorWrap.hidden = true;
    }

    // Alertas
    if (a.alerts && a.alerts.length > 0) {
      el.alertsContainer.hidden = false;
      const itemsHtml = a.alerts
        .map((al) => `<div class="status-banner ${escapeHtml(al.level)}">${escapeHtml(al.message)}</div>`)
        .join("");
      if (a.alerts.length === 1) {
        el.alertsContainer.innerHTML = itemsHtml;
      } else {
        const hasError = a.alerts.some((al) => al.level === "error");
        const countWord = `${a.alerts.length} avisos de auditoria`;
        el.alertsContainer.innerHTML = `
          <details class="alerts-collapsible ${hasError ? "has-error" : ""}" ${hasError ? "open" : ""}>
            <summary class="alerts-summary">${escapeHtml(countWord)} (clique para exibir/ocultar)</summary>
            <div class="alerts-list">${itemsHtml}</div>
          </details>
        `;
      }
    } else {
      el.alertsContainer.hidden = true;
      el.alertsContainer.innerHTML = "";
    }

    // KPIs
    if (a.stats.op_extra_count > 0) {
      el.kpiOpExtraCard.hidden = false;
      el.kpiTotalOpExtra.textContent = fmtBRL(a.stats.total_op_extra);
      el.kpiOpExtraCount.textContent = `${a.stats.op_extra_count} lançamentos (não consome dotação)`;
    } else {
      el.kpiOpExtraCard.hidden = true;
    }

    updateKpis();

    // Filtro de recursos da aba Segmentos
    const recursos = [...new Set(a.por_segmento.map((x) => x.recurso))].sort();
    el.filterRecurso.innerHTML =
      `<option value="all">Todos os recursos</option>` +
      recursos.map((r) => `<option value="${escapeHtml(r)}">${escapeHtml(r)}</option>`).join("");

    // Segmentos zerados
    if (a.segmentos_zerados && a.segmentos_zerados.length > 0) {
      el.tabBtnZerados.hidden = false;
      el.tabBtnZerados.textContent = `Segmentos Zerados (${a.segmentos_zerados.length})`;
      el.tbodyZerados.innerHTML = a.segmentos_zerados
        .map(
          (z) => `<tr><td>${escapeHtml(z.segmento)}</td><td>${escapeHtml(z.recurso)}</td></tr>`
        )
        .join("");
    } else {
      el.tabBtnZerados.hidden = true;
    }

    const encData = computeEncargosData();
    refreshDotacoesDatalist();
    renderInssFilterOptions();
    renderIpremTable(encData);
    renderInssTable(encData);
    updateEncargosSummaryUI(encData);
    renderResumo(encData);
    updateKpis(encData);
    renderSegmentos();
    renderDetalhamento();
  }

  function computeEncargosData() {
    const lancamentos = [];
    const byDotacao = {};
    let totalIprem = 0;
    let totalInss = 0;
    let contabilizadoIprem = 0;
    let contabilizadoInss = 0;
    let pendenteTotal = 0;
    let pendenteCount = 0;

    function ensureDotBucket(dot) {
      if (!byDotacao[dot]) {
        byDotacao[dot] = {
          inss: 0,
          iprem: 0,
          inssItems: [],
          ipremItems: [],
          centros: new Set(),
        };
      }
      return byDotacao[dot];
    }

    for (const row of ipremRows) {
      for (const rec of RESOURCES) {
        const slot = row.recursos[rec];
        if (!isActiveSlot(slot)) continue;
        const ipremDot = String(slot || "").trim();
        const ipremVal = getCellVal("iprem", row.id, rec);
        lancamentos.push({
          tipo: "IPREM",
          centro_custo: row.centro_custo,
          recurso: rec,
          regime: "",
          dotacao: ipremDot,
          valor: ipremVal,
        });
        if (ipremVal !== null && ipremVal !== 0) {
          totalIprem += ipremVal;
          if (ipremDot) {
            const b = ensureDotBucket(ipremDot);
            b.iprem = round2(b.iprem + ipremVal);
            b.ipremItems.push({ label: `${row.centro_custo} (${rec})`, valor: ipremVal });
            b.centros.add(row.centro_custo);
            contabilizadoIprem += ipremVal;
          } else {
            pendenteTotal += ipremVal;
            pendenteCount++;
          }
        }
      }
    }

    for (const row of inssRows) {
      for (const rec of RESOURCES) {
        const slot = row.recursos[rec];
        if (!isActiveSlot(slot)) continue;
        const inssDot = String(slot || "").trim();
        const inssVal = getCellVal("inss", row.id, rec);
        lancamentos.push({
          tipo: "INSS",
          centro_custo: row.centro_custo,
          recurso: rec,
          regime: row.regime,
          dotacao: inssDot,
          valor: inssVal,
        });
        if (inssVal !== null && inssVal !== 0) {
          totalInss += inssVal;
          if (inssDot) {
            const b = ensureDotBucket(inssDot);
            b.inss = round2(b.inss + inssVal);
            const itemLabel = row.regime
              ? `${row.centro_custo} (${row.regime} • ${rec})`
              : `${row.centro_custo} (${rec})`;
            b.inssItems.push({ label: itemLabel, valor: inssVal });
            b.centros.add(row.centro_custo);
            contabilizadoInss += inssVal;
          } else {
            pendenteTotal += inssVal;
            pendenteCount++;
          }
        }
      }
    }

    totalIprem = round2(totalIprem);
    totalInss = round2(totalInss);
    contabilizadoIprem = round2(contabilizadoIprem);
    contabilizadoInss = round2(contabilizadoInss);
    const contabilizadoTotal = round2(contabilizadoIprem + contabilizadoInss);
    pendenteTotal = round2(pendenteTotal);

    return {
      lancamentos,
      byDotacao,
      totals: {
        totalIprem,
        totalInss,
        contabilizadoIprem,
        contabilizadoInss,
        contabilizadoTotal,
        pendenteTotal,
        pendenteCount,
      },
    };
  }

  function getConsolidatedDotacoes(encData = computeEncargosData()) {
    if (!currentAnalysis) return [];
    const map = new Map();
    for (const d of currentAnalysis.dotacoes || []) {
      map.set(d.dotacao, { ...d, isManualOnly: false });
    }
    for (const [dot, info] of Object.entries(encData.byDotacao)) {
      if (!map.has(dot) && (info.inss !== 0 || info.iprem !== 0)) {
        map.set(dot, {
          dotacao: dot,
          qtd: 0,
          valor: 0,
          recursos: [],
          segmentos: [...info.centros].sort((a, b) => a.localeCompare(b, "pt-BR")),
          isManualOnly: true,
        });
      }
    }
    return [...map.values()].sort((a, b) => a.dotacao.localeCompare(b.dotacao, "pt-BR", { numeric: true }));
  }

  function getDotacaoTotals(item, encData) {
    const folha = round2(item.valor);
    const bucket = encData?.byDotacao?.[item.dotacao];
    const inss = bucket ? round2(bucket.inss) : 0;
    const iprem = bucket ? round2(bucket.iprem) : 0;
    const total = round2(folha + inss + iprem);
    return {
      folha,
      inss,
      iprem,
      total,
      inssItems: bucket ? bucket.inssItems : [],
      ipremItems: bucket ? bucket.ipremItems : [],
    };
  }

  function getDotacaoStatus(item, encData) {
    const totals = getDotacaoTotals(item, encData);
    const saldo = saldosMap[item.dotacao];
    if (saldo === null || saldo === undefined) {
      return { ...totals, saldo: null, restante: null, state: "pending", label: "Informar saldo" };
    }
    const restante = round2(saldo - totals.total);
    return restante >= 0
      ? { ...totals, saldo, restante, state: "sufficient", label: "Saldo suficiente" }
      : { ...totals, saldo, restante, state: "insufficient", label: "Saldo insuficiente" };
  }

  function getVisibleResumoRows(encData = computeEncargosData()) {
    if (!currentAnalysis) return [];
    const q = el.searchResumo.value.trim().toLowerCase();
    const sit = el.filterSituacao.value;

    return getConsolidatedDotacoes(encData).filter((d) => {
      const st = getDotacaoStatus(d, encData);
      if (sit !== "all" && st.state !== sit) return false;
      if (!q) return true;
      return (
        d.dotacao.toLowerCase().includes(q) ||
        d.segmentos.some((s) => s.toLowerCase().includes(q)) ||
        d.recursos.some((r) => r.toLowerCase().includes(q)) ||
        (st.inss !== 0 && "inss".includes(q)) ||
        (st.iprem !== 0 && "iprem".includes(q)) ||
        st.inssItems.some((x) => x.label.toLowerCase().includes(q)) ||
        st.ipremItems.some((x) => x.label.toLowerCase().includes(q))
      );
    });
  }

  function refreshDotacoesDatalist() {
    const populate = (datalistEl, rows) => {
      const set = new Set();
      for (const row of rows) {
        for (const rec of RESOURCES) {
          const slot = row.recursos[rec];
          if (isActiveSlot(slot)) {
            const dot = String(slot || "").trim();
            if (dot) set.add(dot);
          }
        }
      }
      datalistEl.innerHTML = [...set]
        .sort((a, b) => a.localeCompare(b, "pt-BR", { numeric: true }))
        .map((dot) => `<option value="${escapeHtml(dot)}"></option>`)
        .join("");
    };
    populate(el.ipremDotacoesDatalist, ipremRows);
    populate(el.inssDotacoesDatalist, inssRows);
  }

  function renderInssFilterOptions() {
    const prev = el.filterInssRegime.value;
    const regs = [...new Set(inssRows.map((r) => r.regime).filter(Boolean))].sort((a, b) =>
      a.localeCompare(b, "pt-BR")
    );
    const hasNone = inssRows.some((r) => !r.regime);

    let html = `<option value="all">Todos os regimes</option>`;
    if (hasNone) {
      html += `<option value="__NONE__">Sem regime (-)</option>`;
    }
    html += regs.map((r) => `<option value="${escapeHtml(r)}">${escapeHtml(r)}</option>`).join("");
    el.filterInssRegime.innerHTML = html;

    if (prev === "all" || (prev === "__NONE__" && hasNone) || regs.includes(prev)) {
      el.filterInssRegime.value = prev;
    } else {
      el.filterInssRegime.value = "all";
    }
  }

  function rowMatchesQuery(row, q, includeRegime) {
    if (!q) return true;
    if (row.centro_custo.toLowerCase().includes(q)) return true;
    if (includeRegime && (row.regime || "").toLowerCase().includes(q)) return true;
    return RESOURCES.some((rec) => {
      const slot = row.recursos[rec];
      return isActiveSlot(slot) && String(slot).toLowerCase().includes(q);
    });
  }

  function renderResourceCell(bucket, row, rec, datalistId) {
    const slot = row.recursos[rec];
    if (slot === "NAO_USAR") {
      return `<td class="center"><span class="badge badge-nao-usar">NÃO USAR</span></td>`;
    }
    if (slot === null || slot === undefined) {
      return `<td class="center"><span class="rec-dash">—</span></td>`;
    }
    const dot = String(slot).trim();
    const val = getCellVal(bucket, row.id, rec);
    const isWarn = val !== null && val !== 0 && !dot;
    const labelBase = `${bucket.toUpperCase()} ${row.centro_custo}${row.regime ? ` ${row.regime}` : ""} - ${rec}`;
    return `
      <td class="num">
        <div class="rec-cell">
          <input
            type="text"
            list="${datalistId}"
            class="dot-mini-input ${isWarn ? "input-warn" : ""}"
            data-role="dot"
            data-id="${escapeHtml(row.id)}"
            data-rec="${escapeHtml(rec)}"
            placeholder="Dot."
            value="${escapeHtml(dot)}"
            aria-label="Dotação ${escapeHtml(labelBase)}"
          />
          <input
            type="text"
            inputmode="decimal"
            class="currency-input rec-val-input"
            data-role="val"
            data-id="${escapeHtml(row.id)}"
            data-rec="${escapeHtml(rec)}"
            placeholder="0,00"
            value="${escapeHtml(fmtInputNumber(val))}"
            aria-label="Valor ${escapeHtml(labelBase)}"
          />
        </div>
      </td>
    `;
  }

  function computeResourceFooterTotals(bucket, visibleRows) {
    const byRec = { "25%": 0, "FUNDEB": 0, "EXTRA 25%": 0 };
    let grandTotal = 0;
    for (const row of visibleRows) {
      for (const rec of RESOURCES) {
        if (!isActiveSlot(row.recursos[rec])) continue;
        const v = getCellVal(bucket, row.id, rec);
        if (v !== null && v !== 0) {
          byRec[rec] += v;
          grandTotal += v;
        }
      }
    }
    return {
      byRec: {
        "25%": round2(byRec["25%"]),
        "FUNDEB": round2(byRec["FUNDEB"]),
        "EXTRA 25%": round2(byRec["EXTRA 25%"]),
      },
      grandTotal: round2(grandTotal),
    };
  }

  function getVisibleIpremRows() {
    const q = el.searchIprem.value.trim().toLowerCase();
    return ipremRows.filter((row) => rowMatchesQuery(row, q, false));
  }

  function renderIpremTable() {
    if (!currentAnalysis) return;
    const rows = getVisibleIpremRows();

    el.tbodyIprem.innerHTML = rows
      .map((row) => {
        const recCells = RESOURCES.map((rec) =>
          renderResourceCell("iprem", row, rec, "ipremDotacoesDatalist")
        ).join("");
        return `
          <tr data-id="${escapeHtml(row.id)}">
            <td><strong>${escapeHtml(row.centro_custo)}</strong></td>
            ${recCells}
            <td class="center">
              <button
                type="button"
                class="btn-icon-remove"
                data-remove-iprem="${escapeHtml(row.id)}"
                title="Remover linha"
                aria-label="Remover linha ${escapeHtml(row.centro_custo)}"
              >&times;</button>
            </td>
          </tr>
        `;
      })
      .join("");

    renderIpremFooter(rows);
  }

  function renderIpremFooter(visibleRows = getVisibleIpremRows()) {
    const { byRec, grandTotal } = computeResourceFooterTotals("iprem", visibleRows);
    el.tfootIprem.innerHTML = `
      <tr>
        <td>TOTAL IPREM EXIBIDO (${visibleRows.length} linhas • ${fmtBRL(grandTotal)})</td>
        <td class="num">${fmtBRL(byRec["25%"])}</td>
        <td class="num">${fmtBRL(byRec["FUNDEB"])}</td>
        <td class="num">${fmtBRL(byRec["EXTRA 25%"])}</td>
        <td></td>
      </tr>
    `;
  }

  function getVisibleInssRows() {
    const q = el.searchInss.value.trim().toLowerCase();
    const regFilter = el.filterInssRegime.value;

    return inssRows.filter((row) => {
      if (regFilter === "__NONE__" && row.regime) return false;
      if (regFilter !== "all" && regFilter !== "__NONE__" && row.regime !== regFilter) return false;
      return rowMatchesQuery(row, q, true);
    });
  }

  function renderInssTable() {
    if (!currentAnalysis) return;
    const rows = getVisibleInssRows();
    let lastCc = null;

    el.tbodyInss.innerHTML = rows
      .map((row) => {
        const isFirstOfCc = row.centro_custo !== lastCc;
        lastCc = row.centro_custo;
        const regHtml = row.regime
          ? `<span class="badge badge-regime">${escapeHtml(row.regime)}</span>`
          : `<span class="badge badge-muted">—</span>`;
        const recCells = RESOURCES.map((rec) =>
          renderResourceCell("inss", row, rec, "inssDotacoesDatalist")
        ).join("");
        return `
          <tr class="${isFirstOfCc ? "cc-group-start" : ""}" data-id="${escapeHtml(row.id)}">
            <td>
              ${
                isFirstOfCc
                  ? `<strong>${escapeHtml(row.centro_custo)}</strong>`
                  : `<span class="cc-meta">${escapeHtml(row.centro_custo)}</span>`
              }
            </td>
            <td class="center">${regHtml}</td>
            ${recCells}
            <td class="center">
              <button
                type="button"
                class="btn-icon-remove"
                data-remove-inss="${escapeHtml(row.id)}"
                title="Remover linha"
                aria-label="Remover linha ${escapeHtml(row.centro_custo)}"
              >&times;</button>
            </td>
          </tr>
        `;
      })
      .join("");

    renderInssFooter(rows);
  }

  function renderInssFooter(visibleRows = getVisibleInssRows()) {
    const { byRec, grandTotal } = computeResourceFooterTotals("inss", visibleRows);
    el.tfootInss.innerHTML = `
      <tr>
        <td>TOTAL INSS EXIBIDO (${visibleRows.length} linhas • ${fmtBRL(grandTotal)})</td>
        <td></td>
        <td class="num">${fmtBRL(byRec["25%"])}</td>
        <td class="num">${fmtBRL(byRec["FUNDEB"])}</td>
        <td class="num">${fmtBRL(byRec["EXTRA 25%"])}</td>
        <td></td>
      </tr>
    `;
  }

  function updateEncargosSummaryUI(encData = computeEncargosData()) {
    const t = encData.totals;
    el.encTotalIprem.textContent = fmtBRL(t.totalIprem);
    el.encTotalInss.textContent = fmtBRL(t.totalInss);
    el.encTotalContabilizado.textContent = fmtBRL(t.contabilizadoTotal);

    const previewEntries = Object.entries(encData.byDotacao)
      .filter(([, info]) => info.inss !== 0 || info.iprem !== 0)
      .sort(([a], [b]) => a.localeCompare(b, "pt-BR", { numeric: true }));

    if (previewEntries.length > 0) {
      el.encargosDotacoesPreview.hidden = false;
      el.encargosPreviewChips.innerHTML = previewEntries
        .map(([dot, info]) => {
          const parts = [];
          if (info.inss !== 0) parts.push(`INSS ${fmtBRL(info.inss)}`);
          if (info.iprem !== 0) parts.push(`IPREM ${fmtBRL(info.iprem)}`);
          return `
            <span class="enc-preview-chip">
              <span class="dot-code">${escapeHtml(dot)}</span>
              <span>${escapeHtml(parts.join(" + "))}</span>
            </span>
          `;
        })
        .join("");
    } else {
      el.encargosDotacoesPreview.hidden = true;
      el.encargosPreviewChips.innerHTML = "";
    }

    if (t.pendenteCount > 0) {
      el.encTotalPendenteWrap.hidden = false;
      el.encTotalPendente.textContent = fmtBRL(t.pendenteTotal);
      el.encargosPendingAlert.hidden = false;
      el.encargosPendingAlert.textContent =
        `Existem ${t.pendenteCount} lançamento(s) de INSS/IPREM totalizando ${fmtBRL(t.pendenteTotal)} sem dotação preenchida. ` +
        `Informe a dotação manual na linha correspondente para contabilizar no Resumo por Dotação.`;
      el.resumoEncargosAlert.hidden = false;
      el.resumoEncargosAlert.textContent =
        `Atenção: ${t.pendenteCount} lançamento(s) na aba "INSS e IPREM" (${fmtBRL(t.pendenteTotal)}) ainda estão sem dotação informada e não entraram nesta tabela.`;
    } else {
      el.encTotalPendenteWrap.hidden = true;
      el.encargosPendingAlert.hidden = true;
      el.encargosPendingAlert.textContent = "";
      el.resumoEncargosAlert.hidden = true;
      el.resumoEncargosAlert.textContent = "";
    }
  }

  function updateKpis(encData = computeEncargosData()) {
    if (!currentAnalysis) return;
    const a = currentAnalysis;
    const consolidated = getConsolidatedDotacoes(encData);
    let totalFolha = 0;
    let totalInss = 0;
    let totalIprem = 0;
    for (const d of consolidated) {
      const t = getDotacaoTotals(d, encData);
      totalFolha += t.folha;
      totalInss += t.inss;
      totalIprem += t.iprem;
    }
    totalFolha = round2(totalFolha);
    totalInss = round2(totalInss);
    totalIprem = round2(totalIprem);
    const totalEncargos = round2(totalInss + totalIprem);
    const totalDotacoes = round2(totalFolha + totalEncargos);
    const opExtra = round2(a.stats.total_op_extra);
    const totalGeral = round2(totalDotacoes + opExtra);

    el.kpiTotalDotacoes.textContent = fmtBRL(totalDotacoes);
    if (totalInss !== 0 || totalIprem !== 0) {
      el.kpiDotacoesCount.textContent =
        `${consolidated.length} dotações • Folha ${fmtBRL(totalFolha)} + Encargos ${fmtBRL(totalEncargos)}`;
    } else {
      el.kpiDotacoesCount.textContent = `${consolidated.length} dotações (${a.stats.budget_entries_count} lançamentos)`;
    }

    el.kpiTotalGeral.textContent = fmtBRL(totalGeral);
    const hasConciliacao = (a.stats.conciliacao_segments ?? 1) > 0;
    const diff = Math.abs(a.stats.total_geral - a.stats.total_conciliacao);
    const baseConciliacao = !hasConciliacao
      ? "Conciliação não informada na planilha"
      : diff < 0.015
        ? "Conciliação exata com Desconto + Líquido"
        : `Diferença de conciliação: ${fmtBRL(a.stats.total_geral - a.stats.total_conciliacao)}`;
    el.kpiConciliacao.textContent =
      totalInss !== 0 || totalIprem !== 0
        ? `${baseConciliacao} • Inclui INSS/IPREM vinculados`
        : baseConciliacao;

    updateKpiConferencia(consolidated, encData);
  }

  function updateKpiConferencia(consolidated = null, encData = computeEncargosData()) {
    if (!currentAnalysis) return;
    const dots = consolidated || getConsolidatedDotacoes(encData);
    let conferidas = 0;
    let insuficientes = 0;
    let valorSuplementar = 0;
    for (const d of dots) {
      const st = getDotacaoStatus(d, encData);
      if (st.state !== "pending") conferidas++;
      if (st.state === "insufficient") {
        insuficientes++;
        valorSuplementar += Math.abs(st.restante);
      }
    }
    valorSuplementar = round2(valorSuplementar);

    el.kpiStatusResumo.textContent = `${conferidas} / ${dots.length}`;
    if (conferidas === 0) {
      el.kpiInsuficientes.textContent = "Informe os saldos na tabela abaixo";
    } else if (insuficientes > 0) {
      el.kpiInsuficientes.textContent = `${insuficientes} dotação(ões) com saldo insuficiente`;
    } else {
      el.kpiInsuficientes.textContent = "Todas as conferidas têm saldo suficiente";
    }

    el.kpiValorSuplementar.textContent = fmtBRL(valorSuplementar);
    el.kpiSuplementarCard.classList.toggle("kpi-alert", valorSuplementar > 0);
    if (conferidas === 0) {
      el.kpiSuplementarSub.textContent = "Informe os saldos na tabela abaixo";
    } else if (insuficientes > 0) {
      el.kpiSuplementarSub.textContent = `Soma dos déficits em ${insuficientes} dotação(ões)`;
    } else {
      el.kpiSuplementarSub.textContent = "Nenhuma dotação com saldo insuficiente";
    }
  }

  function renderResumo(encData = computeEncargosData()) {
    if (!currentAnalysis) return;
    const rows = getVisibleResumoRows(encData);

    el.tbodyResumo.innerHTML = rows
      .map((d) => {
        const st = getDotacaoStatus(d, encData);
        const badgeClass =
          st.state === "sufficient" ? "badge-ok" : st.state === "insufficient" ? "badge-bad" : "badge-muted";
        const restHtml =
          st.restante === null
            ? "—"
            : `<span class="${st.restante < 0 ? "val-neg" : ""}">${fmtBRL(st.restante)}</span>`;
        const inssTitle = st.inssItems.map((x) => `${x.label}: ${fmtBRL(x.valor)}`).join("\n");
        const ipremTitle = st.ipremItems.map((x) => `${x.label}: ${fmtBRL(x.valor)}`).join("\n");
        const inssHtml =
          st.inss !== 0
            ? `<span title="${escapeHtml(inssTitle)}">${fmtBRL(st.inss)}</span><span class="val-calc-sub">${st.inssItems.length} lançamento(s)</span>`
            : "—";
        const ipremHtml =
          st.iprem !== 0
            ? `<span title="${escapeHtml(ipremTitle)}">${fmtBRL(st.iprem)}</span><span class="val-calc-sub">${st.ipremItems.length} centro(s)</span>`
            : "—";
        const origParts = [];
        if (d.isManualOnly) {
          if (st.ipremItems.length > 0) {
            origParts.push(`IPREM: ${st.ipremItems.map((x) => x.label).join(" • ")}`);
          }
          if (st.inssItems.length > 0) {
            origParts.push(`INSS: ${st.inssItems.map((x) => x.label).join(" • ")}`);
          }
        }
        const segSummary = d.isManualOnly
          ? origParts.join(" | ") || "Lançamento manual"
          : d.segmentos.join(" • ");
        const typeBadges = d.isManualOnly
          ? [
              st.inss !== 0 ? `<span class="badge badge-inss">INSS</span>` : "",
              st.iprem !== 0 ? `<span class="badge badge-iprem">IPREM</span>` : "",
            ].join("")
          : "";
        return `
          <tr data-dot="${escapeHtml(d.dotacao)}">
            <td>
              <div class="dot-cell-wrap">
                <span class="dot-code">${escapeHtml(d.dotacao)}</span>
                ${typeBadges}
              </div>
            </td>
            <td class="num">${d.isManualOnly ? "—" : d.qtd}</td>
            <td class="num">${d.isManualOnly ? "—" : fmtBRL(st.folha)}</td>
            <td class="num">${inssHtml}</td>
            <td class="num">${ipremHtml}</td>
            <td class="num" data-role="total"><strong>${fmtBRL(st.total)}</strong></td>
            <td class="num">
              <input
                type="text"
                inputmode="decimal"
                class="currency-input saldo-input"
                data-field="saldo"
                data-dot="${escapeHtml(d.dotacao)}"
                placeholder="0,00"
                value="${escapeHtml(fmtInputNumber(st.saldo))}"
                aria-label="Saldo orçamentário da dotação ${escapeHtml(d.dotacao)}"
              />
            </td>
            <td class="num" data-role="restante">${restHtml}</td>
            <td class="center" data-role="situacao"><span class="badge ${badgeClass}">${st.label}</span></td>
            <td class="sub-list">${escapeHtml(segSummary)}</td>
          </tr>
        `;
      })
      .join("");

    renderResumoFooter(rows, encData);
    updateKpiConferencia(null, encData);
  }

  function renderResumoFooter(visibleRows, encData = computeEncargosData()) {
    const a = currentAnalysis;
    const sumQtd = visibleRows.reduce((acc, r) => acc + r.qtd, 0);

    let sumFolha = 0;
    let sumInss = 0;
    let sumIprem = 0;
    let sumTotal = 0;
    let hasAnyInss = false;
    let hasAnyIprem = false;
    let sumSaldo = 0;
    let hasAnySaldo = false;
    let conferidasCount = 0;
    let insufCount = 0;
    let sumSuplementar = 0;

    for (const r of visibleRows) {
      const st = getDotacaoStatus(r, encData);
      sumFolha += st.folha;
      if (st.inss !== 0) {
        sumInss += st.inss;
        hasAnyInss = true;
      }
      if (st.iprem !== 0) {
        sumIprem += st.iprem;
        hasAnyIprem = true;
      }
      sumTotal += st.total;
      if (st.saldo !== null) {
        sumSaldo += st.saldo;
        hasAnySaldo = true;
        conferidasCount++;
        if (st.state === "insufficient") {
          insufCount++;
          sumSuplementar += Math.abs(st.restante);
        }
      }
    }

    sumFolha = round2(sumFolha);
    sumInss = round2(sumInss);
    sumIprem = round2(sumIprem);
    sumTotal = round2(sumTotal);
    sumSaldo = round2(sumSaldo);
    sumSuplementar = round2(sumSuplementar);
    const sumRestante = hasAnySaldo ? round2(sumSaldo - sumTotal) : null;

    let footHtml = `
      <tr>
        <td>TOTAL DOTAÇÕES ORÇAMENTÁRIAS (${visibleRows.length})</td>
        <td class="num">${sumQtd}</td>
        <td class="num">${fmtBRL(sumFolha)}</td>
        <td class="num">${hasAnyInss ? fmtBRL(sumInss) : "—"}</td>
        <td class="num">${hasAnyIprem ? fmtBRL(sumIprem) : "—"}</td>
        <td class="num">${fmtBRL(sumTotal)}</td>
        <td class="num">${hasAnySaldo ? fmtBRL(sumSaldo) : "—"}</td>
        <td class="num">${sumRestante !== null ? `<span class="${sumRestante < 0 ? "val-neg" : ""}">${fmtBRL(sumRestante)}</span>` : "—"}</td>
        <td class="center"></td>
        <td></td>
      </tr>
    `;

    if (a.op_extra && a.op_extra.qtd > 0) {
      const allInss = encData.totals.contabilizadoInss;
      const allIprem = encData.totals.contabilizadoIprem;
      const totalGeral = round2(a.stats.total_geral + allInss + allIprem);

      footHtml += `
        <tr class="row-op-extra">
          <td>OP EXTRA (Extraorçamentário)</td>
          <td class="num">${a.op_extra.qtd}</td>
          <td class="num">${fmtBRL(a.op_extra.valor)}</td>
          <td class="num">—</td>
          <td class="num">—</td>
          <td class="num">${fmtBRL(a.op_extra.valor)}</td>
          <td class="center" colspan="3"><span class="badge badge-extra">Não consome dotação</span></td>
          <td class="sub-list">Salário Família / Afast. Maternidade INSS</td>
        </tr>
        <tr>
          <td>TOTAL GERAL (Dotações + OP EXTRA)</td>
          <td class="num">${a.stats.entries_count}</td>
          <td class="num">${fmtBRL(a.stats.total_geral)}</td>
          <td class="num">${allInss !== 0 ? fmtBRL(allInss) : "—"}</td>
          <td class="num">${allIprem !== 0 ? fmtBRL(allIprem) : "—"}</td>
          <td class="num">${fmtBRL(totalGeral)}</td>
          <td colspan="4"></td>
        </tr>
      `;
    }

    const supBadge =
      conferidasCount === 0
        ? `<span class="badge badge-muted">Informar saldos</span>`
        : insufCount > 0
          ? `<span class="badge badge-bad">${insufCount} dotação(ões)</span>`
          : `<span class="badge badge-ok">Sem insuficiência</span>`;
    const supValHtml =
      conferidasCount === 0
        ? "—"
        : `<span class="${sumSuplementar > 0 ? "val-neg" : ""}">${fmtBRL(sumSuplementar)}</span>`;
    footHtml += `
      <tr class="row-suplementar ${insufCount > 0 ? "row-suplementar-alert" : ""}">
        <td colspan="7">TOTAL A SER SUPLEMENTADO (Soma dos valores com saldo insuficiente)</td>
        <td class="num">${supValHtml}</td>
        <td class="center">${supBadge}</td>
        <td class="sub-list">${
          insufCount > 0
            ? `Déficit total em ${insufCount} dotação(ões)`
            : "Soma de |Saldo Restante| das dotações negativas"
        }</td>
      </tr>
    `;

    el.tfootResumo.innerHTML = footHtml;
  }

  function renderSegmentos() {
    if (!currentAnalysis) return;
    const q = el.searchSegmentos.value.trim().toLowerCase();
    const rec = el.filterRecurso.value;

    const rows = currentAnalysis.por_segmento.filter((item) => {
      if (rec !== "all" && item.recurso !== rec) return false;
      if (!q) return true;
      return (
        item.segmento.toLowerCase().includes(q) ||
        item.dotacao.toLowerCase().includes(q) ||
        item.recurso.toLowerCase().includes(q)
      );
    });

    const total = rows.reduce((acc, r) => acc + r.valor, 0);
    el.segFilteredTotal.textContent = `Total exibido (${rows.length}): ${fmtBRL(total)}`;

    el.tbodySegmentos.innerHTML = rows
      .map((item) => {
        const comp = item.rubricas.map((r) => `${r.descricao}: ${fmtBRL(r.valor)}`).join(" | ");
        const tipoBadge = item.tipo === "OP EXTRA" ? "badge-extra" : "badge-muted";
        return `
          <tr>
            <td>${escapeHtml(item.segmento)}</td>
            <td>${escapeHtml(item.recurso)}</td>
            <td class="center"><span class="dot-code">${escapeHtml(item.dotacao)}</span></td>
            <td class="center"><span class="badge ${tipoBadge}">${escapeHtml(item.tipo)}</span></td>
            <td class="sub-list">${escapeHtml(comp)}</td>
            <td class="num ${item.valor < 0 ? "val-neg" : ""}"><strong>${fmtBRL(item.valor)}</strong></td>
          </tr>
        `;
      })
      .join("");
  }

  function renderDetalhamento() {
    if (!currentAnalysis) return;
    const q = el.searchDetalhamento.value.trim().toLowerCase();
    const tipo = el.filterTipoDet.value;

    const rows = currentAnalysis.detalhamento.filter((item) => {
      if (tipo !== "all" && item.tipo !== tipo) return false;
      if (!q) return true;
      return (
        item.segmento.toLowerCase().includes(q) ||
        item.descricao.toLowerCase().includes(q) ||
        item.dotacao.toLowerCase().includes(q) ||
        item.recurso.toLowerCase().includes(q)
      );
    });

    const total = rows.reduce((acc, r) => acc + r.valor, 0);
    el.detFilteredTotal.textContent = `Total exibido (${rows.length}): ${fmtBRL(total)}`;

    el.tbodyDetalhamento.innerHTML = rows
      .map((item) => {
        const tipoBadge = item.tipo === "OP EXTRA" ? "badge-extra" : "badge-muted";
        return `
          <tr>
            <td>${escapeHtml(item.segmento)}</td>
            <td>${escapeHtml(item.recurso)}</td>
            <td>${escapeHtml(item.descricao)}</td>
            <td class="center"><span class="dot-code">${escapeHtml(item.dotacao)}</span></td>
            <td class="center"><span class="badge ${tipoBadge}">${escapeHtml(item.tipo)}</span></td>
            <td class="num ${item.valor < 0 ? "val-neg" : ""}">${fmtBRL(item.valor)}</td>
            <td class="center">${item.linha_origem}</td>
          </tr>
        `;
      })
      .join("");
  }

  // Event Listeners
  el.dropzone.addEventListener("click", () => el.fileInput.click());
  el.dropzone.addEventListener("keydown", (e) => {
    if (e.key === "Enter" || e.key === " ") {
      e.preventDefault();
      el.fileInput.click();
    }
  });

  el.fileInput.addEventListener("change", (e) => {
    const f = e.target.files?.[0];
    if (f) analyzeFile(f);
  });

  el.dropzone.addEventListener("dragover", (e) => {
    e.preventDefault();
    el.dropzone.classList.add("drag-over");
  });
  el.dropzone.addEventListener("dragleave", () => el.dropzone.classList.remove("drag-over"));
  el.dropzone.addEventListener("drop", (e) => {
    e.preventDefault();
    el.dropzone.classList.remove("drag-over");
    const f = e.dataTransfer?.files?.[0];
    if (f) analyzeFile(f);
  });

  el.sheetSelector.addEventListener("change", () => {
    if (currentFile) analyzeFile(currentFile, el.sheetSelector.value);
  });

  el.btnNewFile.addEventListener("click", () => {
    el.fileInput.value = "";
    el.workspace.hidden = true;
    el.topbarActions.hidden = true;
    el.uploadSection.hidden = false;
  });

  function activateTab(target) {
    document.querySelectorAll(".tab-btn").forEach((b) => {
      const active = b.dataset.tab === target;
      b.classList.toggle("active", active);
      b.setAttribute("aria-selected", String(active));
    });
    document.querySelectorAll(".tab-panel").forEach((p) => {
      p.classList.toggle("active", p.id === `panel-${target}`);
    });
  }

  // Tabs
  document.querySelectorAll(".tab-btn").forEach((btn) => {
    btn.addEventListener("click", () => activateTab(btn.dataset.tab));
  });

  el.btnGoEncargos.addEventListener("click", () => activateTab("encargos"));
  el.btnBackResumo.addEventListener("click", () => activateTab("resumo"));

  // Edição de saldo em tempo real sem perder foco do input
  el.tbodyResumo.addEventListener("input", (e) => {
    const input = e.target.closest(".saldo-input");
    if (!input || !currentAnalysis) return;
    const dot = input.dataset.dot;
    const parsed = parseCurrencyInput(input.value);

    if (parsed === null) {
      delete saldosMap[dot];
    } else {
      saldosMap[dot] = parsed;
    }
    saveSaldos();

    const encData = computeEncargosData();
    const consolidated = getConsolidatedDotacoes(encData);
    const item = consolidated.find((d) => d.dotacao === dot);
    const tr = input.closest("tr");
    if (item && tr) {
      const st = getDotacaoStatus(item, encData);
      const restCell = tr.querySelector('[data-role="restante"]');
      const sitCell = tr.querySelector('[data-role="situacao"]');
      const badgeClass =
        st.state === "sufficient" ? "badge-ok" : st.state === "insufficient" ? "badge-bad" : "badge-muted";
      restCell.innerHTML =
        st.restante === null
          ? "—"
          : `<span class="${st.restante < 0 ? "val-neg" : ""}">${fmtBRL(st.restante)}</span>`;
      sitCell.innerHTML = `<span class="badge ${badgeClass}">${st.label}</span>`;
    }

    renderResumoFooter(getVisibleResumoRows(encData), encData);
    updateKpiConferencia(consolidated, encData);
  });

  el.tbodyResumo.addEventListener("focusout", (e) => {
    const input = e.target.closest(".saldo-input");
    if (!input) return;
    const parsed = parseCurrencyInput(input.value);
    input.value = parsed === null ? "" : fmtInputNumber(parsed);
  });

  el.searchResumo.addEventListener("input", () => renderResumo());
  el.filterSituacao.addEventListener("change", () => renderResumo());
  el.btnClearSaldos.addEventListener("click", () => {
    saldosMap = {};
    saveSaldos();
    renderResumo();
    showToast("Saldos orçamentários limpos.");
  });

  function buildCustomResources(dot25, dotFundeb, dotExtra) {
    const d25 = String(dot25 || "").trim();
    const dFundeb = String(dotFundeb || "").trim();
    const dExtra = String(dotExtra || "").trim();
    if (!d25 && !dFundeb && !dExtra) {
      return { "25%": "", "FUNDEB": "", "EXTRA 25%": null };
    }
    return {
      "25%": d25 || null,
      "FUNDEB": dFundeb || null,
      "EXTRA 25%": dExtra || null,
    };
  }

  function handleEncargoTableInput(e, bucket, rows, saveFn, footerFn) {
    const input = e.target.closest("input[data-role]");
    if (!input || !currentAnalysis) return;
    const rowId = input.dataset.id;
    const rec = input.dataset.rec;
    const role = input.dataset.role;
    const row = rows.find((r) => r.id === rowId);
    if (!row || !rec) return;

    if (role === "dot") {
      row.recursos[rec] = input.value.trim();
      saveFn();
    } else if (role === "val") {
      setCellVal(bucket, rowId, rec, parseCurrencyInput(input.value));
    }

    const cell = input.closest(".rec-cell");
    const dotInput = cell?.querySelector('input[data-role="dot"]');
    if (dotInput) {
      const val = getCellVal(bucket, rowId, rec);
      const dot = String(row.recursos[rec] || "").trim();
      dotInput.classList.toggle("input-warn", val !== null && val !== 0 && !dot);
    }

    const encData = computeEncargosData();
    footerFn();
    updateEncargosSummaryUI(encData);
    renderResumo(encData);
    updateKpis(encData);
  }

  function handleEncargoTableFocusout(e) {
    const input = e.target.closest("input[data-role]");
    if (!input) return;
    if (input.dataset.role === "val") {
      const parsed = parseCurrencyInput(input.value);
      input.value = parsed === null ? "" : fmtInputNumber(parsed);
    } else if (input.dataset.role === "dot") {
      input.value = input.value.trim();
      refreshDotacoesDatalist();
    }
  }

  // Lançamento de IPREM (por Centro de Custo)
  el.searchIprem.addEventListener("input", () => renderIpremTable());

  function addIpremRowFromInputs() {
    const cc = el.newIpremCcInput.value.trim().replace(/\s+/g, " ");
    if (!cc) {
      showToast("Informe o Centro de Custo para adicionar a linha do IPREM.");
      el.newIpremCcInput.focus();
      return;
    }
    ipremRows.push({
      id: makeRowId("iprem"),
      centro_custo: cc,
      recursos: buildCustomResources(
        el.newIpremDot25Input.value,
        el.newIpremDotFundebInput.value,
        el.newIpremDotExtraInput.value
      ),
    });
    saveIpremRows();
    el.newIpremCcInput.value = "";
    el.newIpremDot25Input.value = "";
    el.newIpremDotFundebInput.value = "";
    el.newIpremDotExtraInput.value = "";
    refreshDotacoesDatalist();
    const encData = computeEncargosData();
    renderIpremTable();
    updateEncargosSummaryUI(encData);
    renderResumo(encData);
    updateKpis(encData);
    showToast(`Linha "${cc}" adicionada ao IPREM.`);
  }

  el.btnAddIpremRow.addEventListener("click", addIpremRowFromInputs);
  el.newIpremDotExtraInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter") {
      e.preventDefault();
      addIpremRowFromInputs();
    }
  });

  el.tbodyIprem.addEventListener("click", (e) => {
    const btn = e.target.closest("[data-remove-iprem]");
    if (!btn) return;
    const rowId = btn.dataset.removeIprem;
    const row = ipremRows.find((r) => r.id === rowId);
    if (
      rowHasAnyValue("iprem", rowId) &&
      !window.confirm(`A linha "${row?.centro_custo || ""}" possui valor preenchido. Deseja removê-la?`)
    ) {
      return;
    }
    ipremRows = ipremRows.filter((r) => r.id !== rowId);
    saveIpremRows();
    clearRowVals("iprem", rowId);
    refreshDotacoesDatalist();
    const encData = computeEncargosData();
    renderIpremTable();
    updateEncargosSummaryUI(encData);
    renderResumo(encData);
    updateKpis(encData);
  });

  el.tbodyIprem.addEventListener("input", (e) =>
    handleEncargoTableInput(e, "iprem", ipremRows, saveIpremRows, renderIpremFooter)
  );
  el.tbodyIprem.addEventListener("focusout", handleEncargoTableFocusout);

  // Lançamento de INSS (por Centro de Custo e Regime)
  el.searchInss.addEventListener("input", () => renderInssTable());
  el.filterInssRegime.addEventListener("change", () => renderInssTable());

  function addInssRowFromInputs() {
    const cc = el.newInssCcInput.value.trim().replace(/\s+/g, " ");
    const regime = el.newInssRegimeInput.value.trim().replace(/\s+/g, " ");
    if (!cc) {
      showToast("Informe o Centro de Custo para adicionar a linha do INSS.");
      el.newInssCcInput.focus();
      return;
    }
    inssRows.push({
      id: makeRowId("inss"),
      centro_custo: cc,
      regime,
      recursos: buildCustomResources(
        el.newInssDot25Input.value,
        el.newInssDotFundebInput.value,
        el.newInssDotExtraInput.value
      ),
    });
    saveInssRows();
    el.newInssCcInput.value = "";
    el.newInssRegimeInput.value = "";
    el.newInssDot25Input.value = "";
    el.newInssDotFundebInput.value = "";
    el.newInssDotExtraInput.value = "";
    refreshDotacoesDatalist();
    renderInssFilterOptions();
    const encData = computeEncargosData();
    renderInssTable();
    updateEncargosSummaryUI(encData);
    renderResumo(encData);
    updateKpis(encData);
    showToast(`Linha "${cc}" adicionada ao INSS.`);
  }

  el.btnAddInssRow.addEventListener("click", addInssRowFromInputs);
  el.newInssDotExtraInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter") {
      e.preventDefault();
      addInssRowFromInputs();
    }
  });

  el.tbodyInss.addEventListener("click", (e) => {
    const btn = e.target.closest("[data-remove-inss]");
    if (!btn) return;
    const rowId = btn.dataset.removeInss;
    const row = inssRows.find((r) => r.id === rowId);
    if (
      rowHasAnyValue("inss", rowId) &&
      !window.confirm(`A linha "${row?.centro_custo || ""}" possui valor preenchido. Deseja removê-la?`)
    ) {
      return;
    }
    inssRows = inssRows.filter((r) => r.id !== rowId);
    saveInssRows();
    clearRowVals("inss", rowId);
    refreshDotacoesDatalist();
    renderInssFilterOptions();
    const encData = computeEncargosData();
    renderInssTable();
    updateEncargosSummaryUI(encData);
    renderResumo(encData);
    updateKpis(encData);
  });

  el.tbodyInss.addEventListener("input", (e) =>
    handleEncargoTableInput(e, "inss", inssRows, saveInssRows, renderInssFooter)
  );
  el.tbodyInss.addEventListener("focusout", handleEncargoTableFocusout);

  el.btnClearEncargosValores.addEventListener("click", () => {
    valoresState = { iprem: {}, inss: {} };
    saveJsonStorage(VALORES_STORAGE_KEY, valoresState);
    const encData = computeEncargosData();
    renderIpremTable();
    renderInssTable();
    updateEncargosSummaryUI(encData);
    renderResumo(encData);
    updateKpis(encData);
    showToast("Valores de INSS e IPREM limpos (dotações mantidas).");
  });

  el.btnResetEncargosPadrao.addEventListener("click", () => {
    if (
      !window.confirm(
        "Deseja restaurar as tabelas padrão de dotações de IPREM e INSS? Os valores digitados serão zerados."
      )
    ) {
      return;
    }
    ipremRows = cloneRows(DEFAULT_IPREM_ROWS);
    inssRows = cloneRows(DEFAULT_INSS_ROWS);
    saveIpremRows();
    saveInssRows();
    valoresState = { iprem: {}, inss: {} };
    saveJsonStorage(VALORES_STORAGE_KEY, valoresState);
    refreshDotacoesDatalist();
    renderInssFilterOptions();
    const encData = computeEncargosData();
    renderIpremTable();
    renderInssTable();
    updateEncargosSummaryUI(encData);
    renderResumo(encData);
    updateKpis(encData);
    showToast("Tabelas padrão de IPREM e INSS restauradas.");
  });

  el.searchSegmentos.addEventListener("input", renderSegmentos);
  el.filterRecurso.addEventListener("change", renderSegmentos);
  el.searchDetalhamento.addEventListener("input", renderDetalhamento);
  el.filterTipoDet.addEventListener("change", renderDetalhamento);

  el.btnCopySummary.addEventListener("click", async () => {
    if (!currentAnalysis) return;
    const encData = computeEncargosData();
    const consolidated = getConsolidatedDotacoes(encData);
    const lines = [
      currentAnalysis.title,
      "Dotação/Fonte\tQtd.\tValor Folha (R$)\tINSS (R$)\tIPREM (R$)\tValor Total (R$)",
    ];
    let sumFolha = 0;
    let sumInss = 0;
    let sumIprem = 0;
    let sumTotal = 0;
    let conferidas = 0;
    let insuficientes = 0;
    let sumSuplementar = 0;
    for (const d of consolidated) {
      const st = getDotacaoStatus(d, encData);
      sumFolha += st.folha;
      sumInss += st.inss;
      sumIprem += st.iprem;
      sumTotal += st.total;
      if (st.state !== "pending") conferidas++;
      if (st.state === "insufficient") {
        insuficientes++;
        sumSuplementar += Math.abs(st.restante);
      }
      lines.push(
        `${d.dotacao}\t${d.qtd}\t${fmtBRL(st.folha)}\t${fmtBRL(st.inss)}\t${fmtBRL(st.iprem)}\t${fmtBRL(st.total)}`
      );
    }
    sumFolha = round2(sumFolha);
    sumInss = round2(sumInss);
    sumIprem = round2(sumIprem);
    sumTotal = round2(sumTotal);
    sumSuplementar = round2(sumSuplementar);

    lines.push(
      `TOTAL DOTAÇÕES\t${currentAnalysis.stats.budget_entries_count}\t${fmtBRL(sumFolha)}\t${fmtBRL(sumInss)}\t${fmtBRL(sumIprem)}\t${fmtBRL(sumTotal)}`
    );
    if (currentAnalysis.op_extra && currentAnalysis.op_extra.qtd > 0) {
      lines.push(
        `OP EXTRA\t${currentAnalysis.op_extra.qtd}\t${fmtBRL(currentAnalysis.op_extra.valor)}\t—\t—\t${fmtBRL(currentAnalysis.op_extra.valor)}`
      );
      lines.push(
        `TOTAL GERAL\t${currentAnalysis.stats.entries_count}\t${fmtBRL(currentAnalysis.stats.total_geral)}\t${fmtBRL(sumInss)}\t${fmtBRL(sumIprem)}\t${fmtBRL(round2(currentAnalysis.stats.total_geral + sumInss + sumIprem))}`
      );
    }
    if (conferidas > 0) {
      lines.push(
        `VALOR A SER SUPLEMENTADO (${insuficientes} dotação(ões))\t\t\t\t\t${fmtBRL(sumSuplementar)}`
      );
    }
    try {
      await navigator.clipboard.writeText(lines.join("\n"));
      showToast("Resumo copiado para a área de transferência.");
    } catch {
      showToast("Não foi possível copiar automaticamente.");
    }
  });

  el.btnExportXlsx.addEventListener("click", async () => {
    if (!currentAnalysis) return;
    const base = (currentAnalysis.filename || "planilha").replace(/\.[^.]+$/, "");
    const outName = `Resumo_Dotacoes_${base}.xlsx`;
    const encData = computeEncargosData();
    try {
      const res = await fetch("/api/export", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          analysis: currentAnalysis,
          saldos: saldosMap,
          encargos_lancamentos: encData.lancamentos,
          output_filename: outName,
        }),
      });
      if (res.status === 401) {
        showLoginView("Sessão expirada. Informe a senha novamente.");
        return;
      }
      if (!res.ok) {
        const err = await res.json();
        throw new Error(err.error || "Erro ao gerar Excel.");
      }
      const blob = await res.blob();
      const url = URL.createObjectURL(blob);
      const link = document.createElement("a");
      link.href = url;
      link.download = outName;
      document.body.appendChild(link);
      link.click();
      link.remove();
      URL.revokeObjectURL(url);
      showToast("Planilha Excel gerada com sucesso.");
    } catch (err) {
      showToast(err.message || "Falha na exportação.");
    }
  });

  el.loginForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    showLoginError("");
    try {
      const res = await fetch("/api/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ password: el.loginPassword.value }),
      });
      const data = await res.json();
      if (!res.ok) {
        showLoginError(data.error || "Falha ao autenticar.");
        return;
      }
      el.loginPassword.value = "";
      showAuthenticatedView();
    } catch {
      showLoginError("Erro de conexão ao validar a senha.");
    }
  });

  el.btnLogout.addEventListener("click", async () => {
    try {
      await fetch("/api/logout", { method: "POST" });
    } catch {
      // ignora erro de rede ao sair
    }
    showLoginView();
  });

  checkAuthStatus();
})();
