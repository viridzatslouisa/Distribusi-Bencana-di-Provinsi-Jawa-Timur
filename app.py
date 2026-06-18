import os
import streamlit as st
import pandas as pd
import plotly.express as px

# =====================================================
# PAGE CONFIG
# =====================================================
st.set_page_config(
    page_title="Dashboard Bencana Jawa Timur",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded",
)

# =====================================================
# PALET WARNA (token sistem warna)
# =====================================================
FOREST = "#3A6351"   # hijau utama / primer
GREEN  = "#5F7161"   # hijau muted
SAGE   = "#A4BE7B"   # hijau muda (aksen)
MIST   = "#D7E8D0"   # hijau sangat muda
BROWN  = "#8B6F47"   # cokelat tanah / sekunder
SAND   = "#F5F1E8"   # latar belakang
CREAM  = "#FBF9F4"   # kartu
DARK   = "#2F3E46"   # teks utama
MUTED  = "#6B7A72"   # teks sekunder

# palet kategorikal "earthy" agar tiap jenis bencana mudah dibedakan
EARTH_PALETTE = [
    "#3A6351", "#8B6F47", "#6B8E7F", "#B5895E", "#9DB17C",
    "#52796F", "#C9A66B", "#7D9D8C", "#A0703B", "#5D4E37",
    "#86A873", "#9C6B3F",
]

# =====================================================
# CSS GLOBAL
# =====================================================
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&family=Sora:wght@600;700;800&display=swap');

html, body, [class*="css"], .stMarkdown, p, span, label {{
    font-family: 'Plus Jakarta Sans', sans-serif;
}}
.stApp {{ background: {SAND}; }}

h1, h2, h3, h4 {{
    font-family: 'Sora', sans-serif !important;
    color: {DARK};
    letter-spacing: -0.4px;
}}

/* ---------- SIDEBAR (selaras dengan palet) ---------- */
section[data-testid="stSidebar"] {{
    background: linear-gradient(180deg, {FOREST} 0%, {DARK} 100%);
}}
section[data-testid="stSidebar"] * {{ color: {CREAM} !important; }}
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3 {{ color: #FFFFFF !important; }}
/* kotak input multiselect */
section[data-testid="stSidebar"] [data-baseweb="select"] > div {{
    background-color: rgba(255,255,255,0.10);
    border: 1px solid rgba(255,255,255,0.28);
    border-radius: 10px;
}}
/* pill / tag terpilih */
section[data-testid="stSidebar"] [data-baseweb="tag"] {{
    background-color: {SAGE} !important;
    border-radius: 8px;
}}
section[data-testid="stSidebar"] [data-baseweb="tag"] span {{ color: {DARK} !important; }}

/* ---------- KARTU METRIK ---------- */
[data-testid="stMetric"] {{
    background: {CREAM};
    border: 1px solid rgba(58,99,81,0.12);
    border-left: 5px solid {FOREST};
    padding: 16px 20px;
    border-radius: 16px;
    box-shadow: 0 4px 14px rgba(47,62,70,0.06);
}}
[data-testid="stMetricLabel"] p {{ color: {MUTED} !important; font-weight: 600; font-size: 0.9rem; }}
[data-testid="stMetricValue"] {{
    color: {DARK} !important;
    font-family: 'Sora', sans-serif !important;
    font-size: 1.7rem !important;
    line-height: 1.2;
}}
[data-testid="stMetricValue"] div {{
    white-space: normal !important;
    overflow: visible !important;
    text-overflow: clip !important;
    overflow-wrap: break-word;
}}

/* ---------- KONTAINER / KARTU GRAFIK ---------- */
[data-testid="stVerticalBlockBorderWrapper"] {{
    background: {CREAM};
    border-radius: 18px !important;
    border: 1px solid rgba(58,99,81,0.10) !important;
    box-shadow: 0 4px 14px rgba(47,62,70,0.05);
    padding: 6px 4px;
}}

/* ---------- TABS ---------- */
.stTabs [data-baseweb="tab-list"] {{ gap: 6px; background: transparent; }}
.stTabs [data-baseweb="tab"] {{
    background: rgba(255,255,255,0.55);
    border-radius: 12px 12px 0 0;
    padding: 10px 20px;
    font-weight: 600;
    color: {MUTED};
}}
.stTabs [aria-selected="true"] {{ background: {FOREST} !important; color: #FFFFFF !important; }}

hr {{ border-color: rgba(58,99,81,0.15); }}
</style>
""", unsafe_allow_html=True)


# =====================================================
# HELPER
# =====================================================
def style_fig(fig, height=380, legend=True, hbar=False):
    """Terapkan tema konsisten ke seluruh grafik plotly."""
    fig.update_layout(
        font=dict(family="Plus Jakarta Sans", color=DARK, size=13),
        plot_bgcolor="white",
        paper_bgcolor="rgba(0,0,0,0)",
        height=height,
        margin=dict(l=10, r=20, t=20, b=10),
        showlegend=legend,
        legend=dict(orientation="h", yanchor="bottom", y=1.02,
                    xanchor="right", x=1, title_text=""),
        hoverlabel=dict(bgcolor="white", font_size=12, font_family="Plus Jakarta Sans"),
        title_text="",
        legend_title_text="",
    )
    # sembunyikan colorbar hanya bila grafik punya coloraxis (cegah teks "undefined")
    fig.update_coloraxes(showscale=False)
    fig.update_xaxes(showgrid=True, gridcolor="rgba(0,0,0,0.05)",
                     zeroline=False, title_text="")
    fig.update_yaxes(showgrid=False, zeroline=False, title_text="")
    if hbar:
        fig.update_yaxes(categoryorder="total ascending")
    return fig


def section_title(text, sub=""):
    sub_html = (f"<div style='color:{MUTED};font-size:0.82rem;margin:0 0 6px 0'>{sub}</div>"
                if sub else "")
    st.markdown(
        f"<div style='font-family:Sora;font-weight:700;font-size:1.05rem;"
        f"color:{DARK};margin:2px 0 0 0'>{text}</div>{sub_html}",
        unsafe_allow_html=True,
    )


def safe_logo(path, width):
    if os.path.exists(path):
        st.image(path, width=width)
    else:
        st.markdown(
            f"<div style='font-size:40px;text-align:center;line-height:1'>🛡️</div>",
            unsafe_allow_html=True,
        )


# =====================================================
# LOAD DATA
# =====================================================
@st.cache_data
def load_data():
    a = pd.read_csv("bencana_kejadian.csv", sep=";")
    b = pd.read_csv("bencana_ditangani.csv", sep=";")
    a.columns = a.columns.str.strip()
    b.columns = b.columns.str.strip()
    return a, b


df_kejadian, df_tangani = load_data()

# peta warna tetap: jenis bencana yang sama -> warna sama di semua grafik
ALL_CATS = sorted(df_kejadian["kategori"].unique())
COLOR_MAP = {c: EARTH_PALETTE[i % len(EARTH_PALETTE)] for i, c in enumerate(ALL_CATS)}

# =====================================================
# HEADER
# =====================================================
c1, c2, c3 = st.columns([1, 6, 1])
with c1:
    safe_logo("logo_provinsi_jatim.png", 78)
with c2:
    st.markdown(
        f"""
        <div style='text-align:center'>
            <div style='font-family:Sora;font-weight:800;font-size:2rem;
                        color:{DARK};line-height:1.1'>
                🌿 Dashboard Analisis Bencana Jawa Timur
            </div>
            <div style='color:{MUTED};font-size:1rem;margin-top:4px'>
                Monitoring Kejadian & Penanganan Bencana · 2021–2025
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with c3:
    safe_logo("logo_kominfo.png", 96)

st.markdown("<hr>", unsafe_allow_html=True)

# =====================================================
# SIDEBAR — FILTER
# =====================================================
st.sidebar.markdown("## 🌿 Filter Dashboard")
st.sidebar.caption("Sesuaikan tampilan data di bawah ini")

tahun_filter = st.sidebar.multiselect(
    "Tahun",
    sorted(df_kejadian["tahun"].unique()),
    default=sorted(df_kejadian["tahun"].unique()),
)
kategori_filter = st.sidebar.multiselect(
    "Jenis Bencana",
    ALL_CATS,
    default=ALL_CATS,
)
kab_filter = st.sidebar.multiselect(
    "Kabupaten/Kota",
    sorted(df_kejadian["nama_kabupaten_kota"].unique()),
    default=sorted(df_kejadian["nama_kabupaten_kota"].unique()),
)

# =====================================================
# FILTER DATA
# =====================================================
filtered = df_kejadian[
    df_kejadian["tahun"].isin(tahun_filter)
    & df_kejadian["kategori"].isin(kategori_filter)
    & df_kejadian["nama_kabupaten_kota"].isin(kab_filter)
]
filtered_tangani = df_tangani[
    df_tangani["tahun"].isin(tahun_filter)
    & df_tangani["kategori"].isin(kategori_filter)
]

# berhenti dengan rapi bila tidak ada data
if filtered.empty:
    st.warning("Tidak ada data untuk kombinasi filter ini. Silakan ubah filter di sidebar.")
    st.stop()

# =====================================================
# KPI
# =====================================================
total_kejadian = int(filtered["jumlah"].sum())
total_tangani = int(filtered_tangani["jumlah"].sum())
persentase = (total_tangani / total_kejadian * 100) if total_kejadian > 0 else 0
kab_tertinggi = filtered.groupby("nama_kabupaten_kota")["jumlah"].sum().idxmax()

k1, k2, k3, k4 = st.columns(4)
k1.metric("🌪️ Total Kejadian", f"{total_kejadian:,}".replace(",", "."))
k2.metric("🚑 Ditangani", f"{total_tangani:,}".replace(",", "."))
k3.metric("📈 Tingkat Penanganan", f"{persentase:.1f}%",
          help="Persentase kejadian yang ditangani dari total kejadian")
k4.metric("📍 Daerah Terdampak Tertinggi",
          kab_tertinggi.replace("KABUPATEN ", "").replace("KOTA ", "").title())

st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

# =====================================================
# TABS
# =====================================================
tab_ringkasan, tab_daerah, tab_detail = st.tabs(
    ["📊  Ringkasan", "🗺️  Eksplorasi per Daerah", "🔥  Detail & Data"]
)

# -----------------------------------------------------
# TAB 1 — RINGKASAN
# -----------------------------------------------------
with tab_ringkasan:
    row1_left, row1_right = st.columns(2)

    # --- Top jenis bencana ---
    with row1_left:
        with st.container(border=True):
            section_title("Jenis Bencana Terbanyak",
                          "Total kejadian per kategori")
            top_bencana = (
                filtered.groupby("kategori")["jumlah"].sum()
                .reset_index().sort_values("jumlah", ascending=False)
            )
            fig1 = px.bar(
                top_bencana, x="jumlah", y="kategori", orientation="h",
                text="jumlah", color="kategori", color_discrete_map=COLOR_MAP,
            )
            fig1.update_traces(textposition="outside", cliponaxis=False)
            st.plotly_chart(style_fig(fig1, legend=False, hbar=True),
                            use_container_width=True)

    # --- Top kabupaten ---
    with row1_right:
        with st.container(border=True):
            section_title("Top 10 Kabupaten/Kota Terdampak",
                          "Daerah dengan kejadian terbanyak")
            top_kab = (
                filtered.groupby("nama_kabupaten_kota")["jumlah"].sum()
                .reset_index().sort_values("jumlah", ascending=False).head(10)
            )
            top_kab["label"] = (top_kab["nama_kabupaten_kota"]
                                .str.replace("KABUPATEN ", "", regex=False)
                                .str.replace("KOTA ", "", regex=False).str.title())
            fig2 = px.bar(
                top_kab, x="jumlah", y="label", orientation="h",
                text="jumlah", color="jumlah",
                color_continuous_scale=[MIST, FOREST],
            )
            fig2.update_traces(textposition="outside", cliponaxis=False)
            st.plotly_chart(style_fig(fig2, legend=False, hbar=True),
                            use_container_width=True)

    # --- Tren tahunan ---
    with st.container(border=True):
        section_title("Tren Kejadian Bencana per Tahun",
                      "Komposisi jenis bencana dari tahun ke tahun")
        trend = (filtered.groupby(["tahun", "kategori"])["jumlah"]
                 .sum().reset_index())
        fig3 = px.bar(
            trend, x="tahun", y="jumlah", color="kategori",
            barmode="stack", color_discrete_map=COLOR_MAP,
        )
        fig3.update_xaxes(type="category")
        st.plotly_chart(style_fig(fig3, height=400), use_container_width=True)

    # --- Kejadian vs Ditangani ---
    with st.container(border=True):
        section_title("Kejadian vs Penanganan",
                      "Perbandingan jumlah kejadian dan yang berhasil ditangani")
        kejadian_compare = filtered.groupby("kategori")["jumlah"].sum().reset_index()
        tangani_compare = filtered_tangani.groupby("kategori")["jumlah"].sum().reset_index()
        compare = pd.merge(
            kejadian_compare, tangani_compare, on="kategori",
            how="outer", suffixes=("_kejadian", "_ditangani"),
        ).fillna(0)
        compare = compare.melt(
            id_vars="kategori",
            value_vars=["jumlah_kejadian", "jumlah_ditangani"],
            var_name="status", value_name="value",
        )
        compare["status"] = compare["status"].map({
            "jumlah_kejadian": "Kejadian", "jumlah_ditangani": "Ditangani",
        })
        fig4 = px.bar(
            compare, x="kategori", y="value", color="status", barmode="group",
            color_discrete_map={"Kejadian": FOREST, "Ditangani": BROWN},
        )
        st.plotly_chart(style_fig(fig4, height=400), use_container_width=True)

    # --- Insight ---
    kategori_data = filtered.groupby("kategori")["jumlah"].sum().reset_index()
    jenis_tertinggi = kategori_data.sort_values("jumlah", ascending=False).iloc[0]
    st.markdown(
        f"""
        <div style="background:linear-gradient(135deg,#E7F2E7 0%,#F3ECE2 100%);
        padding:22px 26px;border-left:8px solid {FOREST};border-radius:16px;margin-top:6px">
            <div style="font-family:Sora;font-weight:700;font-size:1.1rem;color:{DARK}">
                📌 Insight Utama
            </div>
            <p style="margin:10px 0 0 0;color:{DARK};line-height:1.7">
            Jenis bencana paling sering terjadi adalah
            <b>{jenis_tertinggi['kategori']}</b> dengan total
            <b>{int(jenis_tertinggi['jumlah']):,}</b> kejadian.
            Daerah dengan kejadian tertinggi adalah
            <b>{kab_tertinggi.title()}</b>, dan tingkat penanganan bencana
            mencapai <b>{persentase:.1f}%</b>.
            </p>
        </div>
        """.replace(",", "."),
        unsafe_allow_html=True,
    )

# -----------------------------------------------------
# TAB 2 — EKSPLORASI PER DAERAH (fitur baru)
# -----------------------------------------------------
with tab_daerah:
    st.markdown(
        f"<div style='color:{MUTED};margin-bottom:10px'>"
        "Pilih satu daerah untuk melihat bencana apa saja yang terjadi di sana, "
        "lalu bandingkan seberapa luas sebaran tiap jenis bencana di seluruh wilayah.</div>",
        unsafe_allow_html=True,
    )

    daerah_opsi = sorted(filtered["nama_kabupaten_kota"].unique())
    daerah = st.selectbox("🔎 Pilih Kabupaten/Kota", daerah_opsi)

    reg = filtered[filtered["nama_kabupaten_kota"] == daerah]
    reg_by_cat = (reg.groupby("kategori")["jumlah"].sum()
                  .reset_index().sort_values("jumlah", ascending=False))
    reg_by_cat = reg_by_cat[reg_by_cat["jumlah"] > 0]

    total_reg = int(reg["jumlah"].sum())
    top_cat = reg_by_cat.iloc[0]["kategori"] if not reg_by_cat.empty else "-"
    top_cat_val = int(reg_by_cat.iloc[0]["jumlah"]) if not reg_by_cat.empty else 0
    n_jenis = int(reg_by_cat["kategori"].nunique())

    m1, m2, m3 = st.columns(3)
    m1.metric("Total Kejadian di Daerah", f"{total_reg:,}".replace(",", "."))
    m2.metric("Bencana Dominan", top_cat.title() if not reg_by_cat.empty else "-",
              help=f"{top_cat_val:,}".replace(",", ".") + " kejadian")
    m3.metric("Ragam Jenis Bencana", f"{n_jenis} jenis")

    st.markdown("<div style='height:6px'></div>", unsafe_allow_html=True)

    if reg_by_cat.empty:
        st.info("Tidak ada kejadian tercatat di daerah ini untuk filter saat ini.")
    else:
        dleft, dright = st.columns([1, 1])

        # --- Komposisi (donut) ---
        with dleft:
            with st.container(border=True):
                section_title(f"Komposisi Bencana · {daerah.title()}",
                              "Proporsi tiap jenis bencana")
                figd = px.pie(
                    reg_by_cat, names="kategori", values="jumlah", hole=0.58,
                    color="kategori", color_discrete_map=COLOR_MAP,
                )
                figd.update_traces(textposition="inside", textinfo="percent",
                                   sort=False)
                figd.update_layout(
                    annotations=[dict(
                        text=f"<b>{total_reg:,}</b><br>kejadian".replace(",", "."),
                        x=0.5, y=0.5, font=dict(size=18, family="Sora", color=DARK),
                        showarrow=False)]
                )
                st.plotly_chart(style_fig(figd, height=380, legend=True),
                                use_container_width=True)

        # --- Ranking jenis di daerah ---
        with dright:
            with st.container(border=True):
                section_title("Peringkat Jenis Bencana",
                              "Diurutkan dari yang paling banyak")
                figr = px.bar(
                    reg_by_cat.sort_values("jumlah"), x="jumlah", y="kategori",
                    orientation="h", text="jumlah", color="kategori",
                    color_discrete_map=COLOR_MAP,
                )
                figr.update_traces(textposition="outside", cliponaxis=False)
                st.plotly_chart(style_fig(figr, height=380, legend=False, hbar=True),
                                use_container_width=True)

    # --- Sebaran geografis: bencana berdistribusi besar ---
    st.markdown("<hr>", unsafe_allow_html=True)
    with st.container(border=True):
        section_title("Sebaran Geografis Bencana",
                      "Jumlah kabupaten/kota terdampak per jenis — semakin panjang "
                      "batang, semakin luas distribusi bencana tersebut")
        breadth = (
            filtered[filtered["jumlah"] > 0]
            .groupby("kategori")["nama_kabupaten_kota"].nunique()
            .reset_index(name="jumlah_daerah")
            .sort_values("jumlah_daerah", ascending=True)
        )
        total_daerah = filtered["nama_kabupaten_kota"].nunique()
        figb = px.bar(
            breadth, x="jumlah_daerah", y="kategori", orientation="h",
            text="jumlah_daerah", color="jumlah_daerah",
            color_continuous_scale=[SAGE, FOREST],
        )
        figb.update_traces(textposition="outside", cliponaxis=False)
        figb.update_xaxes(range=[0, total_daerah * 1.12])
        st.plotly_chart(style_fig(figb, height=420, legend=False, hbar=True),
                        use_container_width=True)

        luas = breadth.sort_values("jumlah_daerah", ascending=False).iloc[0]
        st.markdown(
            f"<div style='color:{MUTED};font-size:0.9rem'>"
            f"Dari total <b>{total_daerah}</b> kabupaten/kota, bencana "
            f"<b>{luas['kategori']}</b> memiliki distribusi terluas — "
            f"terjadi di <b>{int(luas['jumlah_daerah'])}</b> daerah.</div>",
            unsafe_allow_html=True,
        )

# -----------------------------------------------------
# TAB 3 — DETAIL & DATA
# -----------------------------------------------------
with tab_detail:
    with st.container(border=True):
        section_title("Heatmap Kabupaten/Kota vs Jenis Bencana",
                      "Warna lebih gelap menandakan jumlah kejadian lebih tinggi")
        heat = filtered.pivot_table(
            index="nama_kabupaten_kota", columns="kategori",
            values="jumlah", aggfunc="sum", fill_value=0,
        )
        heat = heat.loc[heat.sum(axis=1).sort_values(ascending=True).index]
        heat.index = (heat.index.str.replace("KABUPATEN ", "", regex=False)
                      .str.replace("KOTA ", "", regex=False).str.title())
        figh = px.imshow(
            heat, aspect="auto", color_continuous_scale="Greens",
            labels=dict(color="Kejadian"),
        )
        figh.update_layout(
            font=dict(family="Plus Jakarta Sans", color=DARK, size=12),
            paper_bgcolor="rgba(0,0,0,0)",
            height=max(420, 22 * len(heat)),
            margin=dict(l=10, r=10, t=10, b=10),
            coloraxis_colorbar=dict(title_text=""),
            title_text="",
            legend_title_text="",
        )
        figh.update_xaxes(side="top", tickangle=-30)
        st.plotly_chart(figh, use_container_width=True)

    with st.container(border=True):
        section_title("Tabel Data Terfilter",
                      "Data mentah sesuai filter yang aktif")
        tabel = (filtered.groupby(["nama_kabupaten_kota", "kategori", "tahun"])["jumlah"]
                 .sum().reset_index().sort_values("jumlah", ascending=False))
        st.dataframe(tabel, use_container_width=True, hide_index=True)
        st.download_button(
            "⬇️ Unduh data (CSV)",
            tabel.to_csv(index=False).encode("utf-8"),
            file_name="data_bencana_terfilter.csv",
            mime="text/csv",
        )