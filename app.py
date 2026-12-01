import streamlit as st
import pandas as pd
import numpy as np
from pathlib import Path

# ============================================================
# SPK PRIORITAS CALON PENERIMA BANTUAN SOSIAL
# Metode: SAW dan Weighted Product (WP)
# Catatan: hasil adalah rekomendasi prioritas untuk verifikasi.
# ============================================================

st.set_page_config(
    page_title="SPK Bantuan Sosial",
    page_icon="🤝",
    layout="wide",
    initial_sidebar_state="expanded"
)

DATA_FILE = Path("data_penerima_bansos.csv")

KRITERIA_DEFAULT = [
    {"kriteria": "Umur", "bobot": 10, "tipe": "Benefit"},
    {"kriteria": "Pekerjaan", "bobot": 12, "tipe": "Benefit"},
    {"kriteria": "Status perkawinan", "bobot": 5, "tipe": "Benefit"},
    {"kriteria": "Pendapatan", "bobot": 18, "tipe": "Cost"},
    {"kriteria": "Desil", "bobot": 15, "tipe": "Cost"},
    {"kriteria": "Kondisi rumah", "bobot": 12, "tipe": "Benefit"},
    {"kriteria": "Jumlah tanggungan", "bobot": 10, "tipe": "Benefit"},
    {"kriteria": "Pendidikan", "bobot": 5, "tipe": "Benefit"},
    {"kriteria": "Aset", "bobot": 8, "tipe": "Cost"},
    {"kriteria": "Disabilitas", "bobot": 5, "tipe": "Benefit"},
]

KOLOM = ["ID", "Nama"] + [x["kriteria"] for x in KRITERIA_DEFAULT]

DATA_DUMMY = [
    ["A001", "Warga 001", 4, 5, 3, 1, 1, 5, 4, 3, 1, 1],
    ["A002", "Warga 002", 3, 4, 2, 2, 2, 4, 3, 2, 2, 1],
    ["A003", "Warga 003", 5, 3, 4, 1, 1, 4, 5, 3, 1, 2],
    ["A004", "Warga 004", 2, 2, 1, 4, 4, 2, 2, 2, 4, 1],
    ["A005", "Warga 005", 4, 5, 3, 2, 2, 5, 5, 4, 2, 1],
]

def data_awal():
    return pd.DataFrame(DATA_DUMMY, columns=KOLOM)

def hitung_saw(df, bobot, tipe):
    """SAW: normalisasi benefit = x/max; cost = min/x."""
    nilai = df[KOLOM[2:]].astype(float)
    normal = pd.DataFrame(index=nilai.index)
    for kolom in nilai.columns:
        if tipe[kolom] == "Benefit":
            pembagi = nilai[kolom].max()
            normal[kolom] = nilai[kolom] / pembagi if pembagi != 0 else 0
        else:
            positif = nilai.loc[nilai[kolom] > 0, kolom]
            minimum = positif.min() if not positif.empty else 0
            normal[kolom] = minimum / nilai[kolom].replace(0, np.nan)
            normal[kolom] = normal[kolom].fillna(0)
    skor = normal.mul(pd.Series(bobot)).sum(axis=1)
    return skor, normal

def hitung_wp(df, bobot, tipe):
    """WP: benefit memakai pangkat +w; cost memakai pangkat -w."""
    nilai = df[KOLOM[2:]].astype(float)
    if (nilai <= 0).any().any():
        raise ValueError("Metode WP memerlukan nilai setiap kriteria lebih besar dari 0.")
    hasil = pd.Series(1.0, index=nilai.index)
    for kolom in nilai.columns:
        pangkat = bobot[kolom] if tipe[kolom] == "Benefit" else -bobot[kolom]
        hasil = hasil * (nilai[kolom] ** pangkat)
    total = hasil.sum()
    preferensi = hasil / total if total != 0 else hasil
    return preferensi

def siapkan_peringkat(df, bobot_input, tipe):
    total_bobot = sum(bobot_input.values())
    if total_bobot <= 0:
        raise ValueError("Jumlah bobot harus lebih besar dari nol.")
    bobot = {k: v / total_bobot for k, v in bobot_input.items()}
    saw, normal = hitung_saw(df, bobot, tipe)
    wp = hitung_wp(df, bobot, tipe)
    hasil = df[["ID", "Nama"]].copy()
    hasil["Nilai SAW"] = saw
    hasil["Peringkat SAW"] = saw.rank(ascending=False, method="min").astype(int)
    hasil["Nilai WP"] = wp
    hasil["Peringkat WP"] = wp.rank(ascending=False, method="min").astype(int)
    return hasil.sort_values("Peringkat SAW"), normal, bobot

# ------------------------- SESSION STATE -------------------------
if "data" not in st.session_state:
    if DATA_FILE.exists():
        try:
            loaded = pd.read_csv(DATA_FILE)
            st.session_state.data = loaded[KOLOM]
        except Exception:
            st.session_state.data = data_awal()
    else:
        st.session_state.data = data_awal()

if "kriteria" not in st.session_state:
    st.session_state.kriteria = pd.DataFrame(KRITERIA_DEFAULT)

# ------------------------------ STYLE -----------------------------
st.markdown("""
<style>
    .stApp { background: #f3f8f7; }
    [data-testid="stSidebar"] { background: linear-gradient(180deg,#103b67 0%,#087e72 100%); }
    [data-testid="stSidebar"] * { color: white !important; }
    h1, h2, h3 { color: #123b5d; }
    div[data-testid="stMetric"] {
        background: white; border: 1px solid #d7e9e5;
        padding: 15px; border-radius: 14px;
    }
    .hero {
        padding: 22px 26px; border-radius: 18px; color: white;
        background: linear-gradient(105deg,#14558a,#0a927c);
        margin-bottom: 18px;
    }
    .hero h1 { color: white; margin-bottom: 4px; }
    .hero p { color: #e9fffa; margin: 0; }
    .note {
        padding: 12px 16px; border-left: 4px solid #0b927b;
        background: #e8f6f1; border-radius: 8px; color: #174b4a;
    }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
  <h1>🤝 SPK Prioritas Penerima Bantuan Sosial</h1>
  <p>Sistem pendukung keputusan berbasis metode SAW dan Weighted Product (WP)</p>
</div>
""", unsafe_allow_html=True)

# ------------------------------ SIDEBAR ---------------------------
st.sidebar.title("⚙️ Pengaturan SPK")
st.sidebar.caption("Atur bobot dan tipe setiap kriteria.")
kriteria_df = st.session_state.kriteria.copy()

with st.sidebar.expander("Bobot & tipe kriteria", expanded=True):
    bobot_input = {}
    tipe = {}
    for _, row in kriteria_df.iterrows():
        nama = row["kriteria"]
        st.markdown(f"**{nama}**")
        c1, c2 = st.columns([1, 1])
        bobot_input[nama] = c1.number_input(
            "Bobot", min_value=0.0, max_value=100.0,
            value=float(row["bobot"]), step=1.0, key=f"bobot_{nama}"
        )
        tipe[nama] = c2.selectbox(
            "Tipe", ["Benefit", "Cost"],
            index=0 if row["tipe"] == "Benefit" else 1,
            key=f"tipe_{nama}"
        )
    st.caption("Bobot akan dinormalisasi otomatis agar totalnya menjadi 1.")

# ------------------------------- MAIN -----------------------------
tab_ringkasan, tab_data, tab_kriteria, tab_hasil, tab_panduan = st.tabs([
    "📊 Ringkasan", "👥 Data Alternatif", "🧮 Kriteria", "🏆 Hasil Perhitungan", "📘 Panduan"
])

with tab_ringkasan:
    df = st.session_state.data
    m1, m2, m3 = st.columns(3)
    m1.metric("Jumlah calon penerima", len(df))
    m2.metric("Jumlah kriteria", len(KOLOM) - 2)
    m3.metric("Metode tersedia", "SAW + WP")
    st.subheader("Gambaran data calon penerima")
    if not df.empty:
        st.dataframe(df[["ID", "Nama"]], use_container_width=True, hide_index=True)
    st.markdown("""
    <div class="note">
    <b>Catatan penggunaan:</b> aplikasi ini membantu menyusun urutan prioritas untuk
    ditinjau petugas. Verifikasi dokumen, kondisi lapangan, aturan program, dan
    keputusan akhir tetap dilakukan oleh pihak berwenang.
    </div>
    """, unsafe_allow_html=True)

with tab_data:
    st.subheader("Kelola data alternatif / calon penerima")
    st.caption("Gunakan skor 1–5 untuk setiap kriteria. ID harus unik.")
    with st.expander("➕ Tambah calon penerima", expanded=False):
        with st.form("form_tambah"):
            new_id = st.text_input("ID calon penerima", placeholder="Contoh: A006")
            new_nama = st.text_input("Nama / kode calon penerima", placeholder="Contoh: Warga 006")
            cols = st.columns(2)
            new_values = {}
            for i, k in enumerate(KOLOM[2:]):
                with cols[i % 2]:
                    new_values[k] = st.number_input(k, min_value=1, max_value=5, value=3, step=1, key=f"new_{i}")
            submitted = st.form_submit_button("Simpan calon penerima", type="primary")
            if submitted:
                if not new_id.strip() or not new_nama.strip():
                    st.error("ID dan nama/kode wajib diisi.")
                elif new_id.strip() in st.session_state.data["ID"].astype(str).values:
                    st.error("ID sudah digunakan. Gunakan ID lain.")
                else:
                    row = {"ID": new_id.strip(), "Nama": new_nama.strip(), **new_values}
                    st.session_state.data = pd.concat([st.session_state.data, pd.DataFrame([row])], ignore_index=True)
                    st.session_state.data.to_csv(DATA_FILE, index=False)
                    st.success("Data berhasil ditambahkan.")
                    st.rerun()

    df = st.session_state.data
    if not df.empty:
        st.markdown("**Ubah atau hapus data yang sudah ada**")
        chosen_id = st.selectbox("Pilih ID calon penerima", df["ID"].astype(str).tolist(), key="pilih_edit")
        current = df[df["ID"].astype(str) == chosen_id].iloc[0]
        with st.form("form_edit"):
            edit_nama = st.text_input("Nama / kode", value=str(current["Nama"]))
            edit_values = {}
            cols = st.columns(2)
            for i, k in enumerate(KOLOM[2:]):
                with cols[i % 2]:
                    edit_values[k] = st.number_input(
                        k, min_value=1, max_value=5, value=int(current[k]),
                        step=1, key=f"edit_{chosen_id}_{i}"
                    )
            save_edit = st.form_submit_button("Simpan perubahan")
            if save_edit:
                idx = st.session_state.data.index[st.session_state.data["ID"].astype(str) == chosen_id][0]
                st.session_state.data.loc[idx, "Nama"] = edit_nama.strip() or str(current["Nama"])
                for k, v in edit_values.items():
                    st.session_state.data.loc[idx, k] = v
                st.session_state.data.to_csv(DATA_FILE, index=False)
                st.success("Perubahan berhasil disimpan.")
                st.rerun()
        if st.button("🗑️ Hapus calon penerima terpilih", type="secondary"):
            st.session_state.data = st.session_state.data[
                st.session_state.data["ID"].astype(str) != chosen_id
            ].reset_index(drop=True)
            st.session_state.data.to_csv(DATA_FILE, index=False)
            st.rerun()
    st.divider()
    st.subheader("Tabel seluruh data")
    st.dataframe(st.session_state.data, use_container_width=True, hide_index=True)
    c1, c2 = st.columns(2)
    with c1:
        csv = st.session_state.data.to_csv(index=False).encode("utf-8")
        st.download_button("⬇️ Unduh data CSV", csv, "data_penerima_bansos.csv", "text/csv")
    with c2:
        if st.button("Isi ulang data dummy"):
            st.session_state.data = data_awal()
            st.session_state.data.to_csv(DATA_FILE, index=False)
            st.rerun()

with tab_kriteria:
    st.subheader("Pengaturan kriteria penilaian")
    st.write("Bobot dan tipe Benefit/Cost dapat diubah melalui panel pengaturan di sebelah kiri.")
    tampil = kriteria_df.copy()
    tampil["Bobot (%)"] = [bobot_input[x] for x in tampil["kriteria"]]
    tampil["Tipe saat ini"] = [tipe[x] for x in tampil["kriteria"]]
    st.dataframe(tampil[["kriteria", "Bobot (%)", "Tipe saat ini"]], use_container_width=True, hide_index=True)
    st.info(
        "Aplikasi memakai skor ordinal 1–5. Untuk kriteria Pendapatan, Desil, dan Aset, "
        "skor 1 berarti kondisi paling rendah dan skor 5 paling tinggi; tipe Cost membuat "
        "nilai yang lebih rendah mendapat prioritas lebih tinggi. Untuk kriteria lain, "
        "tetapkan rubrik skor yang transparan dan konsisten sebelum menginput data."
    )
    st.warning(
        "Umur, status perkawinan, pendidikan, dan disabilitas tidak boleh dijadikan alasan "
        "otomatis untuk menolak bantuan. Pastikan pemilihan kriteria dan bobot sesuai "
        "pedoman resmi program serta ditinjau secara etis."
    )

with tab_hasil:
    st.subheader("Perhitungan dan perbandingan metode")
    df = st.session_state.data.copy()
    if len(df) < 1:
        st.warning("Tambahkan minimal satu calon penerima terlebih dahulu.")
    elif sum(bobot_input.values()) <= 0:
        st.error("Total bobot tidak boleh nol.")
    else:
        try:
            hasil, normal, bobot_normal = siapkan_peringkat(df, bobot_input, tipe)
            st.markdown("**Bobot ternormalisasi**")
            st.write({k: round(v, 4) for k, v in bobot_normal.items()})
            st.markdown("**Peringkat SAW dan WP**")
            st.dataframe(
                hasil.style.format({"Nilai SAW": "{:.4f}", "Nilai WP": "{:.4f}"}),
                use_container_width=True, hide_index=True
            )
            st.markdown("**Perbandingan urutan kedua metode**")
            chart_df = hasil.set_index("Nama")[["Peringkat SAW", "Peringkat WP"]]
            st.bar_chart(chart_df)
            p1, p2 = st.columns(2)
            with p1:
                terbaik_saw = hasil.sort_values("Peringkat SAW").iloc[0]
                st.metric("Peringkat pertama SAW", str(terbaik_saw["Nama"]), f"Nilai {terbaik_saw['Nilai SAW']:.4f}")
            with p2:
                terbaik_wp = hasil.sort_values("Peringkat WP").iloc[0]
                st.metric("Peringkat pertama WP", str(terbaik_wp["Nama"]), f"Nilai {terbaik_wp['Nilai WP']:.4f}")
            st.download_button(
                "⬇️ Unduh hasil peringkat CSV",
                hasil.to_csv(index=False).encode("utf-8"),
                "hasil_peringkat_bansos.csv",
                "text/csv"
            )
        except Exception as e:
            st.error(f"Perhitungan belum dapat dilakukan: {e}")

with tab_panduan:
    st.subheader("Tata cara penggunaan")
    st.markdown("""
    1. **Atur bobot kriteria** pada panel kiri. Bobot menunjukkan tingkat kepentingan relatif.
    2. **Atur tipe kriteria** menjadi Benefit atau Cost.
       - Benefit: semakin besar nilai, semakin diprioritaskan.
       - Cost: semakin kecil nilai, semakin diprioritaskan.
    3. Buka tab **Data Alternatif**, lalu gunakan data dummy atau tambahkan data calon penerima.
    4. Masukkan skor sesuai rubrik yang sudah ditetapkan. Pada versi ini, skor berada pada rentang 1–5.
    5. Buka tab **Hasil Perhitungan** untuk melihat nilai dan peringkat SAW serta WP.
    6. Unduh data dan hasil peringkat dalam format CSV bila diperlukan.
    """)
    st.subheader("Rumus metode")
    st.markdown("""
    **SAW**
    - Benefit: `r_ij = x_ij / max(x_j)`
    - Cost: `r_ij = min(x_j) / x_ij`
    - Nilai akhir: `V_i = Σ (w_j × r_ij)`

    **Weighted Product (WP)**
    - Bobot dinormalisasi terlebih dahulu: `w_j = bobot_j / Σ bobot`
    - Benefit menggunakan pangkat `+w_j`, Cost menggunakan pangkat `−w_j`.
    - Nilai preferensi: `S_i = Π (x_ij ^ w_j)` sesuai tipe, lalu `V_i = S_i / Σ S_i`.
    """)
    st.subheader("Rubrik skor 1–5")
    st.markdown("""
    Buat definisi skor yang terukur untuk setiap kriteria sebelum aplikasi digunakan.
    Contohnya, skor kondisi rumah dapat disusun dari indikator lantai, dinding, atap,
    sanitasi, dan kelayakan ruang. Hindari menebak skor berdasarkan kesan pribadi.
    """)
    st.caption("Data contoh di aplikasi adalah data dummy, bukan data warga sebenarnya.")

st.caption("SPK Bantuan Sosial • Prototipe akademik • SAW & WP")
