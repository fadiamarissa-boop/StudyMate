import streamlit as st

# ==================================
# STUDYMATE - PENGATUR JADWAL BELAJAR
# Versi website menggunakan Streamlit
# ==================================

st.set_page_config(
    page_title="StudyMate",
    page_icon="📚",
    layout="centered"
)

# Menyimpan data selama aplikasi berjalan
if "pelajaran" not in st.session_state:
    st.session_state.pelajaran = []

pelajaran = st.session_state.pelajaran


# 1. FUNGSI REKURSIF
def hitung_total(index):
    if index == len(pelajaran):
        return 0
    return pelajaran[index][1] + hitung_total(index + 1)


# 2. FUNGSI DYNAMIC PROGRAMMING
def jadwal_dinamis(waktu):
    n = len(pelajaran)
    dp = [[0 for j in range(waktu + 1)] for i in range(n + 1)]

    for i in range(1, n + 1):
        durasi = pelajaran[i - 1][1]
        skor = pelajaran[i - 1][2]

        for t in range(waktu + 1):
            dp[i][t] = dp[i - 1][t]

            if durasi <= t:
                nilai = dp[i - 1][t - durasi] + skor
                if nilai > dp[i][t]:
                    dp[i][t] = nilai

    terpilih = []
    sisa_waktu = waktu

    for i in range(n, 0, -1):
        if dp[i][sisa_waktu] != dp[i - 1][sisa_waktu]:
            terpilih.append(i - 1)
            sisa_waktu -= pelajaran[i - 1][1]

    return terpilih


# 3. FUNGSI GREEDY
def urutkan_greedy(terpilih):
    for i in range(len(terpilih)):
        for j in range(len(terpilih) - 1 - i):
            a = terpilih[j]
            b = terpilih[j + 1]

            rasio_a = pelajaran[a][2] / pelajaran[a][1]
            rasio_b = pelajaran[b][2] / pelajaran[b][1]

            if rasio_a < rasio_b:
                terpilih[j], terpilih[j + 1] = b, a

    return terpilih


# ==================================
# TAMPILAN WEBSITE
# ==================================
st.title("📚 StudyMate")
st.subheader("Pengatur Jadwal Belajar")
st.write("Atur mata pelajaran dan susun jadwal belajar sesuai waktu yang kamu miliki.")

with st.sidebar:
    st.header("📖 Menu StudyMate")
    menu = st.radio(
        "Pilih halaman:",
        ["Beranda", "Tambah Pelajaran", "Daftar Pelajaran", "Buat Jadwal"]
    )
    st.divider()
    st.caption("StudyMate membantu mengatur waktu belajar dengan lebih terencana.")

if menu == "Beranda":
    st.markdown("### Selamat datang di StudyMate!")
    st.write("Aplikasi sederhana untuk membantu kamu memilih pelajaran berdasarkan prioritas dan waktu belajar.")
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Jumlah Pelajaran", len(pelajaran))
    with col2:
        st.metric("Total Durasi", f"{hitung_total(0)} menit")
    st.info("Gunakan menu di samping untuk menambahkan pelajaran, melihat daftar, atau membuat jadwal.")
    st.markdown("**Fitur utama:**")
    st.write("- Menambahkan mata pelajaran dan durasinya")
    st.write("- Menentukan prioritas rendah, sedang, atau tinggi")
    st.write("- Menyusun jadwal sesuai batas waktu belajar")
    st.write("- Menghitung total dan sisa waktu belajar")

elif menu == "Tambah Pelajaran":
    st.markdown("### ➕ Tambah Mata Pelajaran")
    with st.form("form_pelajaran", clear_on_submit=True):
        nama = st.text_input("Nama mata pelajaran", placeholder="Contoh: Matematika")
        durasi = st.number_input("Durasi belajar (menit)", min_value=1, max_value=1440, value=30, step=5)
        kategori = st.selectbox("Prioritas", ["Rendah", "Sedang", "Tinggi"])
        submitted = st.form_submit_button("Simpan Pelajaran", use_container_width=True)

        if submitted:
            if not nama.strip():
                st.error("Nama mata pelajaran harus diisi.")
            else:
                skor = {"Rendah": 1, "Sedang": 2, "Tinggi": 3}[kategori]
                pelajaran.append([nama.strip(), int(durasi), skor, kategori])
                st.success(f"Pelajaran {nama.strip()} berhasil ditambahkan!")

elif menu == "Daftar Pelajaran":
    st.markdown("### 📝 Daftar Mata Pelajaran")
    if not pelajaran:
        st.warning("Belum ada mata pelajaran. Tambahkan terlebih dahulu melalui menu Tambah Pelajaran.")
    else:
        for i, data in enumerate(pelajaran, start=1):
            with st.container(border=True):
                c1, c2 = st.columns([3, 1])
                with c1:
                    st.markdown(f"**{i}. {data[0]}**")
                    st.caption(f"Durasi: {data[1]} menit")
                with c2:
                    st.write(data[3])
        st.write(f"**Total seluruh durasi: {hitung_total(0)} menit**")
        if st.button("Hapus Semua Pelajaran", type="secondary"):
            st.session_state.pelajaran = []
            st.rerun()

elif menu == "Buat Jadwal":
    st.markdown("### 🗓️ Buat Jadwal Belajar")
    if not pelajaran:
        st.warning("Tambahkan mata pelajaran terlebih dahulu.")
    else:
        st.write(f"Total durasi semua pelajaran: **{hitung_total(0)} menit**")
        waktu = st.number_input("Waktu belajar yang tersedia (menit)", min_value=1, max_value=10000, value=120, step=5)

        if st.button("Buat Jadwal", type="primary", use_container_width=True):
            terpilih = jadwal_dinamis(int(waktu))
            terpilih = urutkan_greedy(terpilih)

            st.markdown("#### Hasil Jadwal Belajar StudyMate")
            if not terpilih:
                st.warning("Belum ada pelajaran yang dapat dipilih dengan batas waktu tersebut.")
            else:
                total_waktu = 0
                for i, index in enumerate(terpilih, start=1):
                    data = pelajaran[index]
                    total_waktu += data[1]
                    st.write(f"**{i}. {data[0]}** — {data[1]} menit · Prioritas {data[3]}")

                st.success("Jadwal belajar berhasil dibuat!")
                c1, c2 = st.columns(2)
                c1.metric("Total waktu terpakai", f"{total_waktu} menit")
                c2.metric("Sisa waktu", f"{int(waktu) - total_waktu} menit")

            st.caption(f"Total durasi seluruh mata pelajaran: {hitung_total(0)} menit")

st.divider()
st.caption("StudyMate | Belajar lebih teratur, waktu lebih terencana.")
