import streamlit as st
import math
from decimal import Decimal, ROUND_SIGNIFICANT

# ─── Configuração da página ───────────────────────────────────────────────────
st.set_page_config(
    page_title="CalcFarma",
    page_icon="⚗️",
    layout="centered",
    initial_sidebar_state="collapsed",
)

st.markdown("""
<style>
/* Fonte e espaçamento geral */
html, body, [class*="css"] { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; }

/* Remove margem extra do topo */
.block-container { padding-top: 1.5rem; padding-bottom: 2rem; }

/* Título do app */
h1 { font-size: 1.5rem !important; font-weight: 600 !important; color: #1D4ED8 !important; }

/* Abas */
.stTabs [data-baseweb="tab-list"] { gap: 4px; }
.stTabs [data-baseweb="tab"] {
    border-radius: 8px;
    font-weight: 500;
    font-size: 0.9rem;
    padding: 6px 14px;
}

/* Caixas de resultado */
.result-box {
    background: #EFF6FF;
    border: 1.5px solid #93C5FD;
    border-radius: 12px;
    padding: 1rem 1.1rem;
    margin-top: 0.5rem;
}
.result-box h3 {
    font-size: 0.7rem;
    font-weight: 600;
    color: #3B82F6;
    letter-spacing: 0.8px;
    text-transform: uppercase;
    margin-bottom: 4px;
}
.result-big {
    font-size: 2rem;
    font-weight: 700;
    color: #1D4ED8;
    line-height: 1.1;
}
.result-unit { font-size: 0.9rem; color: #3B82F6; margin-top: 2px; }
.result-steps {
    margin-top: 10px;
    padding-top: 10px;
    border-top: 1px solid #BFDBFE;
    font-size: 0.82rem;
    color: #1E40AF;
    line-height: 1.7;
}

/* Grade de conversões */
.conv-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 8px;
    margin-top: 10px;
}
.conv-cell {
    background: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-radius: 9px;
    padding: 10px 12px;
}
.conv-cell.hl { background: #EFF6FF; border-color: #93C5FD; }
.conv-cell .lbl { font-size: 0.7rem; color: #64748B; margin-bottom: 2px; }
.conv-cell .val { font-size: 1rem; font-weight: 600; color: #1E293B; }
.conv-cell.hl .val { color: #1D4ED8; }

/* Divisor entre seções */
hr { border: none; border-top: 1px solid #F1F5F9; margin: 1rem 0; }

/* Métrica secundária */
.sub-metric {
    font-size: 0.85rem;
    color: #3B82F6;
    margin-top: 4px;
}
</style>
""", unsafe_allow_html=True)

# ─── Utilitários ─────────────────────────────────────────────────────────────

def fmt(n: float, sig: int = 5) -> str:
    """Formata número com significância adequada, sem notação científica desnecessária."""
    if n is None or not math.isfinite(n):
        return "—"
    if n == 0:
        return "0"
    magnitude = math.floor(math.log10(abs(n))) if n != 0 else 0
    if magnitude >= 4:
        return f"{n:,.1f}".replace(",", "X").replace(".", ",").replace("X", ".")
    elif magnitude >= 0:
        decimals = max(0, sig - 1 - magnitude)
        return f"{n:.{decimals}f}".replace(".", ",")
    elif magnitude >= -3:
        decimals = sig - 1 - magnitude
        return f"{n:.{decimals}f}".replace(".", ",")
    else:
        return f"{n:.3e}"

def validate_positive(val, label):
    """Retorna (valor, erro). Erro é None se ok."""
    if val is None or val <= 0:
        return None, f"⚠️ {label} deve ser maior que zero."
    return val, None

# ─── Cabeçalho ───────────────────────────────────────────────────────────────
st.title("⚗️ CalcFarma")
st.caption("Calculadora para laboratório e farmácia · v1.0")

# ─── Abas ────────────────────────────────────────────────────────────────────
tab_dil, tab_conv, tab_dose = st.tabs(["💧 Diluição", "🔁 Concentrações", "💊 Dose"])


# ════════════════════════════════════════════════════════════════════════════
#  ABA 1 — DILUIÇÃO
# ════════════════════════════════════════════════════════════════════════════
with tab_dil:
    st.subheader("Calculadora de Diluição")
    st.latex(r"C_1 \times V_1 = C_2 \times V_2")
    st.caption("Selecione a variável desconhecida e preencha as demais.")

    CONC_UNITS = ["%", "mg/mL", "µg/mL", "ng/mL", "mmol/L", "mol/L", "UI/mL"]
    VOL_UNITS  = ["mL", "L", "µL"]

    unknown = st.selectbox(
        "Variável a calcular",
        ["V₁ — volume a retirar do estoque",
         "C₁ — concentração do estoque",
         "C₂ — concentração final",
         "V₂ — volume final"],
        index=0,
        key="dil_unknown"
    )
    unknown_key = unknown[0:2].strip()  # "V₁", "C₁", etc.

    st.markdown("**Solução inicial**")
    col_c1a, col_c1b = st.columns([3, 1])
    with col_c1a:
        c1_val = st.number_input("C₁ — concentração inicial", min_value=0.0, step=0.1,
                                  format="%.6g", key="c1_val",
                                  disabled=(unknown_key == "C₁"))
    with col_c1b:
        c1_unit = st.selectbox("", CONC_UNITS, key="c1_unit", label_visibility="hidden")

    col_v1a, col_v1b = st.columns([3, 1])
    with col_v1a:
        v1_val = st.number_input("V₁ — volume inicial", min_value=0.0, step=0.1,
                                  format="%.6g", key="v1_val",
                                  disabled=(unknown_key == "V₁"))
    with col_v1b:
        v1_unit = st.selectbox("", VOL_UNITS, key="v1_unit", label_visibility="hidden")

    st.markdown("**Solução final**")
    col_c2a, col_c2b = st.columns([3, 1])
    with col_c2a:
        c2_val = st.number_input("C₂ — concentração final", min_value=0.0, step=0.1,
                                  format="%.6g", key="c2_val",
                                  disabled=(unknown_key == "C₂"))
    with col_c2b:
        c2_unit = st.selectbox("", CONC_UNITS, key="c2_unit", label_visibility="hidden")

    col_v2a, col_v2b = st.columns([3, 1])
    with col_v2a:
        v2_val = st.number_input("V₂ — volume final", min_value=0.0, step=0.1,
                                  format="%.6g", key="v2_val",
                                  disabled=(unknown_key == "V₂"))
    with col_v2b:
        v2_unit = st.selectbox("", VOL_UNITS, key="v2_unit", label_visibility="hidden")

    if st.button("Calcular diluição", type="primary", use_container_width=True, key="btn_dil"):
        errors = []
        inputs = {"C₁": c1_val, "V₁": v1_val, "C₂": c2_val, "V₂": v2_val}
        for k, v in inputs.items():
            if k != unknown_key and v <= 0:
                errors.append(f"{k} deve ser maior que zero.")

        if errors:
            for e in errors:
                st.error(e)
        else:
            try:
                if unknown_key == "V₁":
                    result = (c2_val * v2_val) / c1_val
                    unit   = v1_unit
                    formula = f"V₁ = (C₂ × V₂) / C₁ = ({fmt(c2_val)} {c2_unit} × {fmt(v2_val)} {v2_unit}) / {fmt(c1_val)} {c1_unit}"
                    solvent = v2_val - result
                    preparo = (f"📋 Retire **{fmt(result)} {unit}** da solução estoque ({fmt(c1_val)} {c1_unit}) "
                               f"e complete com **{fmt(solvent)} {v2_unit}** de solvente até {fmt(v2_val)} {v2_unit}."
                               if solvent > 0 else "")

                elif unknown_key == "C₁":
                    result = (c2_val * v2_val) / v1_val
                    unit   = c1_unit
                    formula = f"C₁ = (C₂ × V₂) / V₁ = ({fmt(c2_val)} {c2_unit} × {fmt(v2_val)} {v2_unit}) / {fmt(v1_val)} {v1_unit}"
                    preparo = ""

                elif unknown_key == "C₂":
                    result = (c1_val * v1_val) / v2_val
                    unit   = c2_unit
                    formula = f"C₂ = (C₁ × V₁) / V₂ = ({fmt(c1_val)} {c1_unit} × {fmt(v1_val)} {v1_unit}) / {fmt(v2_val)} {v2_unit}"
                    preparo = ""

                elif unknown_key == "V₂":
                    result = (c1_val * v1_val) / c2_val
                    unit   = v2_unit
                    formula = f"V₂ = (C₁ × V₁) / C₂ = ({fmt(c1_val)} {c1_unit} × {fmt(v1_val)} {v1_unit}) / {fmt(c2_val)} {c2_unit}"
                    solvent = result - v1_val
                    preparo = (f"📋 Tome **{fmt(v1_val)} {v1_unit}** da solução ({fmt(c1_val)} {c1_unit}) "
                               f"e complete com **{fmt(solvent)} {v2_unit}** de solvente."
                               if solvent > 0 else "")

                if not math.isfinite(result) or result < 0:
                    st.error("Resultado inválido. Verifique os valores inseridos.")
                else:
                    st.markdown(f"""
                    <div class="result-box">
                        <h3>{unknown_key} =</h3>
                        <div class="result-big">{fmt(result)}</div>
                        <div class="result-unit">{unit}</div>
                        <div class="result-steps">
                            <strong>Fórmula:</strong> {formula}
                            {"<br>" + preparo if preparo else ""}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

                    copy_text = f"{unknown_key} = {fmt(result)} {unit}\n\nFórmula: {formula}"
                    if preparo:
                        copy_text += f"\n{preparo}"
                    st.code(copy_text, language=None)

            except ZeroDivisionError:
                st.error("Divisão por zero. Verifique se algum denominador está zerado.")
            except Exception as ex:
                st.error(f"Erro inesperado: {ex}")


# ════════════════════════════════════════════════════════════════════════════
#  ABA 2 — CONVERSOR DE CONCENTRAÇÕES
# ════════════════════════════════════════════════════════════════════════════
with tab_conv:
    st.subheader("Conversor de Concentrações")
    st.caption("Converte entre as principais unidades usadas em farmácia e laboratório.")

    col_sub, col_mw = st.columns(2)
    with col_sub:
        substance = st.text_input("Substância (opcional)", placeholder="Ex: Glicose", key="conv_sub")
    with col_mw:
        mol_wt = st.number_input("Peso Molecular (g/mol)", min_value=0.0, step=1.0,
                                  format="%.4g", key="conv_mw",
                                  help="Necessário para converter de/para mmol/L e mol/L")

    CONV_UNIT_LABELS = {
        "pct":   "%",
        "gL":    "g/L",
        "mgmL":  "mg/mL",
        "ugmL":  "µg/mL",
        "ngmL":  "ng/mL",
        "mmolL": "mmol/L",
        "molL":  "mol/L",
    }

    col_va, col_vu = st.columns([3, 1])
    with col_va:
        conv_val = st.number_input("Valor", min_value=0.0, step=0.001,
                                   format="%.6g", key="conv_val")
    with col_vu:
        conv_unit_key = st.selectbox("Unidade", list(CONV_UNIT_LABELS.keys()),
                                     format_func=lambda k: CONV_UNIT_LABELS[k],
                                     key="conv_unit_sel")

    if st.button("Converter", type="primary", use_container_width=True, key="btn_conv"):
        needs_mw = conv_unit_key in ("mmolL", "molL")
        if needs_mw and (mol_wt is None or mol_wt <= 0):
            st.error("Informe o Peso Molecular para converter de mmol/L ou mol/L.")
        elif conv_val <= 0:
            st.error("Insira um valor maior que zero.")
        else:
            # Normaliza tudo para mg/mL
            to_mgmL = {
                "pct":   lambda v: v * 10,
                "gL":    lambda v: v,
                "mgmL":  lambda v: v,
                "ugmL":  lambda v: v / 1e3,
                "ngmL":  lambda v: v / 1e6,
                "mmolL": lambda v: (v * mol_wt) / 1e3,
                "molL":  lambda v: v * mol_wt,
            }
            mgmL = to_mgmL[conv_unit_key](conv_val)

            conversions = [
                ("pct",   "%",     mgmL / 10),
                ("gL",    "g/L",   mgmL),
                ("mgmL",  "mg/mL", mgmL),
                ("ugmL",  "µg/mL", mgmL * 1e3),
                ("ngmL",  "ng/mL", mgmL * 1e6),
            ]
            if mol_wt and mol_wt > 0:
                conversions.append(("mmolL", "mmol/L", (mgmL / mol_wt) * 1e3))
                conversions.append(("molL",  "mol/L",  mgmL / mol_wt))

            title = f"Equivalências{' — ' + substance if substance else ''}"
            st.markdown(f"**{title}**")

            cells_html = ""
            for key, lbl, val in conversions:
                hl = "hl" if key == conv_unit_key else ""
                cells_html += f"""
                <div class="conv-cell {hl}">
                    <div class="lbl">{lbl}</div>
                    <div class="val">{fmt(val)}</div>
                </div>"""

            st.markdown(f'<div class="conv-grid">{cells_html}</div>', unsafe_allow_html=True)

            # Texto para copiar
            lines = "\n".join(f"{lbl}: {fmt(val)}" for _, lbl, val in conversions)
            st.code(f"{'— ' + substance + chr(10) if substance else ''}{lines}", language=None)


# ════════════════════════════════════════════════════════════════════════════
#  ABA 3 — CALCULADORA DE DOSE
# ════════════════════════════════════════════════════════════════════════════
with tab_dose:
    st.subheader("Calculadora de Dose")

    dose_mode = st.radio(
        "Modo de cálculo",
        ["Por peso (mg/kg)", "Por BSA — Mosteller (mg/m²)"],
        horizontal=True,
        key="dose_mode"
    )

    st.markdown("---")

    if dose_mode == "Por peso (mg/kg)":
        col_d1, col_d2 = st.columns([3, 1])
        with col_d1:
            dose_per_kg = st.number_input("Dose prescrita", min_value=0.0, step=0.1,
                                          format="%.6g", key="dose_per_kg")
        with col_d2:
            dose_kg_unit = st.selectbox("", ["mg/kg", "µg/kg", "mg/kg/dia", "UI/kg"],
                                        key="dose_kg_unit", label_visibility="hidden")

        pt_weight = st.number_input("Peso do paciente (kg)", min_value=0.0, step=0.1,
                                    format="%.4g", key="pt_weight")
    else:
        col_d1, col_d2 = st.columns([3, 1])
        with col_d1:
            dose_per_bsa = st.number_input("Dose prescrita", min_value=0.0, step=0.1,
                                           format="%.6g", key="dose_per_bsa")
        with col_d2:
            dose_bsa_unit = st.selectbox("", ["mg/m²", "µg/m²", "UI/m²"],
                                         key="dose_bsa_unit", label_visibility="hidden")

        bsa_col1, bsa_col2 = st.columns(2)
        with bsa_col1:
            bsa_weight = st.number_input("Peso (kg)", min_value=0.0, step=0.1,
                                         format="%.4g", key="bsa_weight")
        with bsa_col2:
            bsa_height = st.number_input("Altura (cm)", min_value=0.0, step=1.0,
                                         format="%.4g", key="bsa_height")

    st.markdown("---")

    freq = st.number_input("Frequência (doses/dia) — opcional",
                           min_value=1, step=1, value=1, key="dose_freq")

    col_dc, col_du = st.columns([3, 1])
    with col_dc:
        drug_conc = st.number_input("Concentração disponível — opcional",
                                    min_value=0.0, step=0.1, format="%.6g", key="drug_conc")
    with col_du:
        drug_conc_unit = st.selectbox("", ["mg/mL", "µg/mL", "UI/mL"],
                                      key="drug_conc_unit", label_visibility="hidden")

    if st.button("Calcular dose", type="primary", use_container_width=True, key="btn_dose"):

        if dose_mode == "Por peso (mg/kg)":
            if dose_per_kg <= 0:
                st.error("A dose prescrita deve ser maior que zero.")
            elif pt_weight <= 0:
                st.error("O peso do paciente deve ser maior que zero.")
            else:
                is_day   = "/dia" in dose_kg_unit
                unit_base = dose_kg_unit.replace("/kg/dia", "").replace("/kg", "")
                total_dose = dose_per_kg * pt_weight

                col_r1, col_r2 = st.columns(2)
                with col_r1:
                    st.metric("Dose total", f"{fmt(total_dose)} {unit_base}")
                if is_day and freq > 1:
                    with col_r2:
                        st.metric("Dose por administração", f"{fmt(total_dose / freq)} {unit_base}")

                if drug_conc > 0:
                    vol = total_dose / drug_conc
                    st.metric("Volume a administrar", f"{fmt(vol)} mL",
                              delta=f"{fmt(vol / freq)} mL/dose" if freq > 1 else None)

                with st.expander("Ver cálculo detalhado"):
                    st.markdown(f"""
**Fórmula:** dose total = dose prescrita × peso
**Substituindo:** {fmt(dose_per_kg)} {dose_kg_unit} × {fmt(pt_weight)} kg = **{fmt(total_dose)} {unit_base}**
{"" if not (is_day and freq > 1) else f"**Por dose:** {fmt(total_dose)} / {freq} = **{fmt(total_dose / freq)} {unit_base}**"}
{"" if drug_conc <= 0 else f"**Volume:** {fmt(total_dose)} {unit_base} ÷ {fmt(drug_conc)} {drug_conc_unit} = **{fmt(total_dose / drug_conc)} mL**"}
                    """)

                copy_lines = [
                    f"Dose total: {fmt(total_dose)} {unit_base}",
                    f"Cálculo: {fmt(dose_per_kg)} {dose_kg_unit} × {fmt(pt_weight)} kg",
                ]
                if is_day and freq > 1:
                    copy_lines.append(f"Por dose: {fmt(total_dose / freq)} {unit_base}")
                if drug_conc > 0:
                    copy_lines.append(f"Volume: {fmt(total_dose / drug_conc)} mL")
                st.code("\n".join(copy_lines), language=None)

        else:  # BSA
            if dose_per_bsa <= 0:
                st.error("A dose prescrita deve ser maior que zero.")
            elif bsa_weight <= 0 or bsa_height <= 0:
                st.error("Peso e altura devem ser maiores que zero.")
            else:
                bsa = math.sqrt((bsa_weight * bsa_height) / 3600)
                unit_base = dose_bsa_unit.replace("/m²", "")
                total_dose = dose_per_bsa * bsa

                col_r1, col_r2, col_r3 = st.columns(3)
                with col_r1:
                    st.metric("BSA (Mosteller)", f"{bsa:.4f} m²")
                with col_r2:
                    st.metric("Dose total", f"{fmt(total_dose)} {unit_base}")
                if drug_conc > 0:
                    vol = total_dose / drug_conc
                    with col_r3:
                        st.metric("Volume", f"{fmt(vol)} mL")

                with st.expander("Ver cálculo detalhado"):
                    st.markdown(f"""
**BSA (Mosteller):** √(peso × altura / 3600) = √({bsa_weight} × {bsa_height} / 3600) = **{bsa:.4f} m²**
**Dose total:** {fmt(dose_per_bsa)} {dose_bsa_unit} × {bsa:.4f} m² = **{fmt(total_dose)} {unit_base}**
{"" if drug_conc <= 0 else f"**Volume:** {fmt(total_dose)} {unit_base} ÷ {fmt(drug_conc)} {drug_conc_unit} = **{fmt(total_dose / drug_conc)} mL**"}
                    """)

                copy_lines = [
                    f"BSA: {bsa:.4f} m²",
                    f"Dose total: {fmt(total_dose)} {unit_base}",
                ]
                if drug_conc > 0:
                    copy_lines.append(f"Volume: {fmt(total_dose / drug_conc)} mL")
                st.code("\n".join(copy_lines), language=None)

# ─── Rodapé ──────────────────────────────────────────────────────────────────
st.divider()
st.caption("CalcFarma · Uso profissional sob responsabilidade do operador · v1.0")
