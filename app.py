import streamlit as st
import requests

# ============================================================
# APLIKASI YASIN & TAHLIL - VERSI 2
# Navigasi menggunakan tombol yang mengubah halaman aktif.
# ============================================================

st.set_page_config(
    page_title="Yasin & Tahlil",
    page_icon="🌙",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------- KONFIGURASI TEMA ----------
st.markdown("""
<style>
.stApp { background: #f3f7f2; }
[data-testid="stHeader"] { background: rgba(243,247,242,.92); }
.hero {
    background: linear-gradient(135deg, #103b30, #287052);
    color: white; padding: 30px 22px; border-radius: 20px;
    text-align: center; margin-bottom: 18px;
}
.hero h1 { color: #f4e5b4; margin: 4px 0 0 0; font-size: 2.2rem; }
.hero p { color: #e5efe8; margin: 8px 0 0 0; }
div.stButton > button {
    width: 100%; min-height: 48px; border-radius: 12px;
    border: 1px solid #cbdccf; background: white; color: #174b38;
    font-weight: 600; white-space: normal;
}
div.stButton > button:hover {
    background: #e5f0e7; border-color: #287052; color: #103b30;
}
.arabic {
    font-family: "Amiri", "Noto Naskh Arabic", "Traditional Arabic", serif;
    font-size: 30px; line-height: 2.1; text-align: right;
    direction: rtl; color: #153f32; padding: 8px 2px;
}
.latin { font-size: 16px; line-height: 1.85; color: #365b49; }
.translation { font-size: 15px; line-height: 1.8; color: #27352d; }
.note { color: #63766a; font-size: 13px; }
div[data-testid="stMetric"] {
    background: white; padding: 14px; border-radius: 14px;
    border: 1px solid #dce8dd;
}
</style>
""", unsafe_allow_html=True)

# ---------- DATA BACAAN DASAR ----------
TAHLIL = [
    {
        "judul": "Istighfar",
        "arab": "أَسْتَغْفِرُ اللَّهَ الْعَظِيمَ",
        "latin": "Astaghfirullāhal-'aẓīm.",
        "arti": "Aku memohon ampun kepada Allah Yang Mahaagung.",
        "catatan": "Dibaca sesuai tuntunan atau kebiasaan majelis."
    },
    {
        "judul": "Tahlil",
        "arab": "لَا إِلَٰهَ إِلَّا اللَّهُ",
        "latin": "Lā ilāha illallāh.",
        "arti": "Tidak ada Tuhan yang berhak disembah selain Allah.",
        "catatan": "Dibaca sesuai jumlah pengulangan dalam panduan yang digunakan."
    },
    {
        "judul": "Tasbih",
        "arab": "سُبْحَانَ اللَّهِ",
        "latin": "Subḥānallāh.",
        "arti": "Mahasuci Allah.",
        "catatan": ""
    },
    {
        "judul": "Tahmid",
        "arab": "الْحَمْدُ لِلَّهِ",
        "latin": "Alḥamdulillāh.",
        "arti": "Segala puji bagi Allah.",
        "catatan": ""
    },
    {
        "judul": "Takbir",
        "arab": "اللَّهُ أَكْبَرُ",
        "latin": "Allāhu akbar.",
        "arti": "Allah Mahabesar.",
        "catatan": ""
    },
    {
        "judul": "Shalawat Nabi",
        "arab": "اللَّهُمَّ صَلِّ عَلَىٰ سَيِّدِنَا مُحَمَّدٍ",
        "latin": "Allāhumma ṣalli 'alā sayyidinā Muḥammad.",
        "arti": "Ya Allah, limpahkanlah rahmat kepada junjungan kami Nabi Muhammad.",
        "catatan": ""
    },
    {
        "judul": "Doa untuk kaum muslimin",
        "arab": "اللَّهُمَّ اغْفِرْ لِلْمُؤْمِنِينَ وَالْمُؤْمِنَاتِ وَالْمُسْلِمِينَ وَالْمُسْلِمَاتِ، الْأَحْيَاءِ مِنْهُمْ وَالْأَمْوَاتِ",
        "latin": "Allāhummaghfir lil-mu'minīna wal-mu'mināti wal-muslimīna wal-muslimāt, al-aḥyā'i minhum wal-amwāt.",
        "arti": "Ya Allah, ampunilah orang-orang mukmin laki-laki dan perempuan, muslim laki-laki dan perempuan, baik yang masih hidup maupun yang telah meninggal.",
        "catatan": ""
    },
]

DOA_ARWAH = {
    "judul": "Doa untuk orang yang telah meninggal",
    "arab": "اللَّهُمَّ اغْفِرْ لَهُ وَارْحَمْهُ وَعَافِهِ وَاعْفُ عَنْهُ",
    "latin": "Allāhummaghfir lahu warḥamhu wa 'āfihi wa'fu 'anhu.",
    "arti": "Ya Allah, ampunilah dia, rahmatilah dia, sejahterakanlah dia, dan maafkanlah kesalahannya. Untuk perempuan, lafaz 'lahu' dapat diganti 'lahā'."
}
DOA_PENUTUP = {
    "judul": "Doa memohon kebaikan",
    "arab": "رَبَّنَا آتِنَا فِي الدُّنْيَا حَسَنَةً وَفِي الْآخِرَةِ حَسَنَةً وَقِنَا عَذَابَ النَّارِ",
    "latin": "Rabbanā ātinā fid-dunyā ḥasanah, wa fil-ākhirati ḥasanah, wa qinā 'ażāban-nār.",
    "arti": "Ya Tuhan kami, berilah kami kebaikan di dunia dan kebaikan di akhirat, serta lindungilah kami dari azab neraka."
}

# ---------- STATE ----------
if "page" not in st.session_state:
    st.session_state.page = "Beranda"
if "bookmarks" not in st.session_state:
    st.session_state.bookmarks = []

def go(page):
    st.session_state.page = page

def show_reading(item, key=None):
    with st.container(border=True):
        st.markdown(f"### {item['judul']}")
        st.markdown(f"<div class='arabic'>{item['arab']}</div>", unsafe_allow_html=True)
        with st.expander("Lihat tulisan latin dan terjemahan", expanded=True):
            st.markdown(f"<div class='latin'><b>Latin:</b> {item.get('latin', 'Belum tersedia')}</div>", unsafe_allow_html=True)
            st.markdown(f"<div class='translation'><b>Artinya:</b> {item['arti']}</div>", unsafe_allow_html=True)
        if item.get("catatan"):
            st.caption(item["catatan"])
        if key is not None:
            label = "★ Tersimpan" if key in st.session_state.bookmarks else "☆ Simpan bacaan"
            if st.button(label, key=f"bookmark_{key}"):
                if key in st.session_state.bookmarks:
                    st.session_state.bookmarks.remove(key)
                else:
                    st.session_state.bookmarks.append(key)
                st.rerun()

@st.cache_data(ttl=86400, show_spinner=False)
def get_yasin():
    """Mengambil ayat Surah Yasin dari Al-Qur'an Cloud API."""
    urls = {
        "arab": "https://api.alquran.cloud/v1/surah/36/quran-uthmani",
        "arti": "https://api.alquran.cloud/v1/surah/36/id.indonesian",
        "latin": "https://api.alquran.cloud/v1/surah/36/en.transliteration",
    }
    data = {}
    for name, url in urls.items():
        response = requests.get(url, timeout=25)
        response.raise_for_status()
        payload = response.json()
        if payload.get("code") != 200:
            raise ValueError(f"API untuk {name} tidak mengembalikan data yang benar.")
        data[name] = payload["data"]["ayahs"]

    if not (len(data["arab"]) == len(data["arti"]) == len(data["latin"]) == 83):
        raise ValueError("Jumlah ayat dari sumber data tidak sesuai.")

    return [
        {
            "nomor": data["arab"][i]["numberInSurah"],
            "arab": data["arab"][i]["text"],
            "latin": data["latin"][i]["text"],
            "arti": data["arti"][i]["text"],
        }
        for i in range(83)
    ]

def page_header(title, subtitle=""):
    st.subheader(title)
    if subtitle:
        st.caption(subtitle)

# ---------- HEADER ----------
st.markdown("""
<div class="hero">
  <div style="font-size:38px">☾</div>
  <h1>يَاسِين وَتَهْلِيل</h1>
  <h2 style="color:white; margin:2px 0">YASIN & TAHLIL</h2>
  <p>Panduan bacaan Yasin, dzikir, tahlil, dan doa</p>
</div>
""", unsafe_allow_html=True)

# ---------- NAVIGASI SIDEBAR ----------
PAGES = ["Beranda", "Surah Yasin", "Bacaan Tahlil", "Doa", "Bookmark", "Tentang"]
with st.sidebar:
    st.markdown("## 🌿 Menu Aplikasi")
    st.caption("Pilih halaman yang ingin dibuka.")
    selected = st.radio(
        "Navigasi",
        PAGES,
        index=PAGES.index(st.session_state.page),
        label_visibility="collapsed",
        key="page_radio",
    )
    if selected != st.session_state.page:
        st.session_state.page = selected
        st.rerun()
    st.divider()
    st.caption("Yasin & Tahlil • Versi 2")

# ---------- HALAMAN BERANDA ----------
if st.session_state.page == "Beranda":
    st.markdown("## Assalamu'alaikum warahmatullahi wabarakatuh")
    st.write("Selamat datang. Aplikasi ini membantu membuka bacaan Surah Yasin, dzikir, tahlil, dan doa dalam satu tempat.")
    a, b, c = st.columns(3)
    a.metric("Surah Yasin", "83 ayat")
    b.metric("Menu utama", "6 halaman")
    c.metric("Warna tema", "Hijau")

    st.markdown("### Mulai membaca")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("📖 Buka Surah Yasin", use_container_width=True):
            go("Surah Yasin")
            st.rerun()
        if st.button("🤲 Buka Bacaan Tahlil", use_container_width=True):
            go("Bacaan Tahlil")
            st.rerun()
        if st.button("💚 Buka Doa", use_container_width=True):
            go("Doa")
            st.rerun()
    with col2:
        if st.button("⭐ Lihat Bookmark", use_container_width=True):
            go("Bookmark")
            st.rerun()
        if st.button("ℹ️ Tentang Aplikasi", use_container_width=True):
            go("Tentang")
            st.rerun()

    st.markdown("### Urutan bacaan")
    st.markdown("""
    1. Membaca Surah Yasin.
    2. Membaca istighfar dan dzikir.
    3. Membaca tahlil dan shalawat.
    4. Membaca doa untuk kaum muslimin dan orang yang telah meninggal.
    5. Membaca doa penutup.
    """)
    st.info("Pilih tombol di atas atau menu di sebelah kiri untuk berpindah halaman.")

# ---------- HALAMAN SURAH YASIN ----------
elif st.session_state.page == "Surah Yasin":
    page_header("📖 Surah Yasin", "Surah ke-36 dalam Al-Qur'an, terdiri dari 83 ayat.")
    st.warning("Koneksi internet diperlukan untuk mengambil teks Arab, transliterasi, dan terjemahan.")
    if st.button("Muat / Muat ulang Surah Yasin", type="primary"):
        st.session_state.load_yasin = True
        st.rerun()

    if st.session_state.get("load_yasin", False):
        try:
            with st.spinner("Memuat 83 ayat Surah Yasin..."):
                ayahs = get_yasin()
            st.success("Surah Yasin berhasil dimuat.")
            q = st.text_input("Cari nomor ayat (1–83)", placeholder="Misalnya 10")
            if q.strip():
                if q.strip().isdigit() and 1 <= int(q.strip()) <= 83:
                    ayahs = [x for x in ayahs if x["nomor"] == int(q.strip())]
                else:
                    st.warning("Masukkan nomor ayat dari 1 sampai 83.")
                    ayahs = []
            for ayah in ayahs:
                show_reading({
                    "judul": f"Ayat {ayah['nomor']}",
                    "arab": ayah["arab"],
                    "latin": ayah["latin"],
                    "arti": ayah["arti"],
                }, key=f"yasin_{ayah['nomor']}")
        except requests.RequestException:
            st.error("Tidak dapat terhubung ke sumber bacaan. Periksa internet, lalu tekan tombol muat ulang.")
        except Exception as exc:
            st.error(f"Bacaan belum dapat dimuat: {exc}")
    else:
        st.info("Tekan tombol 'Muat / Muat ulang Surah Yasin' untuk menampilkan seluruh ayat.")

# ---------- HALAMAN TAHLIL ----------
elif st.session_state.page == "Bacaan Tahlil":
    page_header("🤲 Bacaan Tahlil", "Dzikir dan bacaan dasar. Susunan serta jumlah pengulangan dapat berbeda menurut panduan setempat.")
    for i, item in enumerate(TAHLIL, start=1):
        show_reading(item, key=f"tahlil_{i}")
    st.warning("Daftar ini merupakan bacaan dasar, bukan pengganti buku tahlil lengkap yang digunakan keluarga atau majelis. Periksa urutan dan lafaz kepada pembimbing agama.")

# ---------- HALAMAN DOA ----------
elif st.session_state.page == "Doa":
    page_header("💚 Doa", "Contoh doa ringkas setelah rangkaian bacaan.")
    show_reading(DOA_ARWAH, key="doa_arwah")
    show_reading(DOA_PENUTUP, key="doa_penutup")
    st.caption("Gunakan panduan doa yang telah diperiksa oleh guru atau pembimbing agama untuk kegiatan resmi.")

# ---------- HALAMAN BOOKMARK ----------
elif st.session_state.page == "Bookmark":
    page_header("⭐ Bookmark", "Bacaan yang kamu simpan selama sesi aplikasi ini.")
    if not st.session_state.bookmarks:
        st.info("Belum ada bacaan tersimpan. Buka Surah Yasin atau Tahlil, lalu tekan tombol ☆ Simpan bacaan.")
    else:
        for saved in st.session_state.bookmarks:
            st.write(f"• {saved}")
        if st.button("Hapus semua bookmark"):
            st.session_state.bookmarks = []
            st.rerun()
    st.caption("Catatan: bookmark versi ini tersimpan selama sesi browser aktif; belum disimpan permanen.")

# ---------- HALAMAN TENTANG ----------
elif st.session_state.page == "Tentang":
    page_header("ℹ️ Tentang Aplikasi")
    st.write("Yasin & Tahlil adalah aplikasi web sederhana untuk membantu pengguna membuka bacaan Surah Yasin, dzikir/tahlil dasar, dan doa.")
    st.markdown("""
    **Teknologi yang digunakan**
    - Python sebagai bahasa pemrograman.
    - Streamlit sebagai kerangka antarmuka web.
    - Al-Qur'an Cloud API sebagai sumber data Surah Yasin.

    **Fitur aplikasi**
    - Navigasi halaman melalui menu dan tombol beranda.
    - Teks Arab, transliterasi, dan terjemahan Surah Yasin.
    - Bacaan dzikir/tahlil dasar.
    - Doa ringkas.
    - Bookmark bacaan selama sesi aktif.
    """)
    st.markdown("**Catatan:** transliterasi hanya alat bantu. Pelajari makhraj dan tajwid melalui guru mengaji dan periksa bacaan Arab dengan mushaf tepercaya.")

st.divider()
st.markdown("<p class='note' style='text-align:center'>Yasin & Tahlil • Semoga bermanfaat</p>", unsafe_allow_html=True)
