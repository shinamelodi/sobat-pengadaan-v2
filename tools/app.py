"""Sobat Pengadaan Studio — Upload .docx/.md, rapikan format via Gemini, edit artikel, dan rebuild Astro."""
from __future__ import annotations

import os

import streamlit as st

import converter as cv

st.set_page_config(
    page_title="Sobat Pengadaan Studio — Pengelola Artikel",
    page_icon=":material/description:",
    layout="wide",
)

# Sidebar: Gemini API Settings (never stored in repo)
with st.sidebar:
    st.subheader(":material/auto_fix_high: Gemini Formatter")
    st.caption(
        "Opsional. Digunakan untuk merapikan struktur Markdown (paragraf, kutipan definisi, tabel, "
        "dan penekanan kata kunci) tanpa mengubah substansi hukum."
    )
    default_key = os.environ.get("GEMINI_API_KEY", "")
    gemini_api_key = st.text_input(
        "Gemini API Key",
        value=default_key,
        type="password",
        placeholder="AIza...",
        help="Ambil API key dari Google AI Studio (aistudio.google.com). Hanya disimpan di sesi browser ini.",
    )
    gemini_model = st.selectbox(
        "Model Gemini",
        options=["gemini-3.5-flash-lite", "gemini-3.5-flash", "gemini-3.5-pro"],
        index=0,
        help="gemini-3.5-flash-lite cepat dan hemat untuk merapikan tata letak Markdown.",
    )
    if gemini_api_key.strip():
        st.success("API key siap digunakan.", icon=":material/key:")
    else:
        st.info("Isi API key untuk mengaktifkan tombol Rapikan Format.", icon=":material/info:")

# Header
st.title("Sobat Pengadaan Studio")
st.caption(
    "Unggah file `.docx` atau `.md` untuk memperbarui artikel website secara otomatis, "
    "rapikan format penulisan dengan Gemini API, atau sunting langsung konten yang sudah tayang."
)

articles = cv.list_articles()
stage_ids = cv.STAGE_IDS

# Mode switcher
mode = st.segmented_control(
    "Pilih menu",
    options=["Upload .docx / .md", "Edit artikel yang ada", "Daftar artikel & build"],
    default="Upload .docx / .md",
    label_visibility="collapsed",
)

if not mode:
    mode = "Upload .docx / .md"

st.divider()

# ==============================================================================
# MODE 1: UPLOAD .DOCX / .MD -> OTOMATIS KONVERSI & SIMPAN KE src/content/artikel
# ==============================================================================
if mode == "Upload .docx / .md":
    col_left, col_right = st.columns([1, 1.35], gap="large")

    with col_left:
        with st.container(border=True):
            st.subheader(":material/upload_file: Unggah dokumen")
            uploaded = st.file_uploader(
                "Pilih file artikel (.docx atau .md)",
                type=["docx", "md"],
                help="File Word (.docx) akan dikonversi otomatis ke Markdown rapi lengkap dengan tabel & checklist.",
            )

            target_mode = st.segmented_control(
                "Tujuan penyimpanan",
                options=["Perbarui artikel yang ada", "Tambah sebagai artikel baru"],
                default="Perbarui artikel yang ada",
            )

            auto_perlkpp = st.checkbox(
                "Otomatis perbarui rujukan PerLKPP 12/2021 → PerLKPP 3/2026",
                value=True,
                help="Mengganti rujukan aktif Peraturan LKPP No. 12 Tahun 2021 yang sudah dicabut menjadi Peraturan LKPP No. 3 Tahun 2026.",
            )

            selected_existing = None
            if target_mode == "Perbarui artikel yang ada" and articles:
                labels = [f"#{a.number:02d} [{cv.STAGE_LABELS[a.stage]}] {a.title}" for a in articles]
                choice = st.selectbox(
                    "Pilih artikel yang akan diperbarui",
                    options=range(len(articles)),
                    format_func=lambda i: labels[i],
                )
                selected_existing = articles[choice]

        if uploaded is not None:
            file_key = f"{uploaded.name}:{uploaded.size}:{auto_perlkpp}"
            if st.session_state.get("last_upload_key") != file_key:
                raw_bytes = uploaded.getvalue()
                if uploaded.name.lower().endswith(".docx"):
                    parsed_title, parsed_body = cv.convert_docx_bytes(
                        raw_bytes, fallback_title=uploaded.name.rsplit(".", 1)[0]
                    )
                else:
                    raw_text = raw_bytes.decode("utf-8", errors="replace")
                    if raw_text.startswith("---"):
                        parts = raw_text.split("---", 2)
                        parsed_body = parts[2].strip() + "\n" if len(parts) >= 3 else raw_text
                    else:
                        parsed_body = raw_text.strip() + "\n"
                    parsed_title = uploaded.name.rsplit(".", 1)[0].replace("-", " ").title()

                perlkpp_hits = 0
                if auto_perlkpp:
                    parsed_body, perlkpp_hits = cv.upgrade_perlkpp_3_2026(parsed_body)

                st.session_state["last_upload_key"] = file_key
                st.session_state["up_title"] = parsed_title
                st.session_state["up_body"] = parsed_body
                st.session_state["up_body_prev"] = None
                st.session_state["up_desc"] = cv.extract_description(parsed_body)
                st.session_state["up_hits"] = perlkpp_hits

            if st.session_state.get("up_hits", 0) > 0:
                st.info(
                    f"{st.session_state['up_hits']} baris rujukan PerLKPP 12/2021 otomatis diperbarui ke Peraturan LKPP No. 3 Tahun 2026.",
                    icon=":material/gavel:",
                )

            with st.container(border=True):
                st.subheader(":material/tune: Metadata artikel")
                default_title = selected_existing.title if selected_existing else st.session_state.get("up_title", "")
                default_slug = (
                    selected_existing.slug
                    if selected_existing
                    else cv.slugify(st.session_state.get("up_title", "artikel-baru"))
                )
                default_num = selected_existing.number if selected_existing else cv.next_article_number(articles)
                default_stage_idx = stage_ids.index(selected_existing.stage) if selected_existing else 0
                default_draft = selected_existing.draft if selected_existing else False

                title_in = st.text_input("Judul artikel", value=default_title)
                slug_in = st.text_input(
                    "Slug URL (nama file .md)",
                    value=default_slug,
                    disabled=selected_existing is not None,
                    help="Saat memperbarui artikel yang ada, slug dikunci agar alamat URL tidak berubah.",
                )

                c1, c2 = st.columns(2)
                with c1:
                    num_in = st.number_input("Nomor urut", min_value=1, max_value=999, value=int(default_num), step=1)
                with c2:
                    stage_in = st.selectbox(
                        "Tahap pengadaan",
                        options=stage_ids,
                        index=default_stage_idx,
                        format_func=lambda s: cv.STAGE_LABELS[s],
                    )

                desc_in = st.text_area(
                    "Ringkasan / deskripsi SEO",
                    value=st.session_state.get("up_desc", ""),
                    height=80,
                )
                draft_in = st.toggle("Simpan sebagai draft (belum tayang di web)", value=default_draft)
                rebuild_after = st.checkbox("Langsung rebuild website Astro setelah simpan", value=True)

                if st.button("Simpan ke website", type="primary", icon=":material/save:", width="stretch"):
                    body_to_save = st.session_state.get("up_body", "")
                    if not title_in.strip() or not body_to_save.strip():
                        st.error("Judul dan isi artikel tidak boleh kosong.")
                    else:
                        saved_path, backup_path = cv.save_article(
                            slug=slug_in,
                            title=title_in,
                            number=int(num_in),
                            stage=stage_in,
                            description=desc_in,
                            draft=draft_in,
                            body=body_to_save,
                        )
                        msg = f"Tersimpan ke `{saved_path.name}`."
                        if backup_path:
                            msg += f" Cadangan versi sebelumnya disimpan di `tools/.backups/{backup_path.name}`."
                        st.success(msg, title="Artikel berhasil disimpan", icon=":material/check_circle:")

                        if rebuild_after:
                            with st.spinner("Membangun ulang situs Astro (`npm run build`)..."):
                                ok, out = cv.run_astro_build()
                            if ok:
                                st.success("Folder `dist/` sudah diperbarui dan siap tayang.", title="Rebuild selesai")
                            else:
                                st.error("Rebuild gagal. Lihat detail di bawah.", title="Error build")
                                st.code(out)

    with col_right:
        if uploaded is not None:
            bar1, bar2, bar3 = st.columns([1.4, 1.3, 0.7], vertical_alignment="bottom")
            with bar1:
                view_mode = st.segmented_control(
                    "Tampilan konten",
                    options=["Edit Markdown", "Pratinjau bacaan"],
                    default="Edit Markdown",
                    label_visibility="collapsed",
                )
            with bar2:
                polish_clicked = st.button(
                    "Rapikan format (Gemini)",
                    icon=":material/auto_fix_high:",
                    disabled=not gemini_api_key.strip(),
                    width="stretch",
                    help="Merapikan paragraf, blockquote definisi, tabel, & penekanan tanpa mengubah substansi hukum.",
                )
            with bar3:
                undo_clicked = st.button(
                    "Undo",
                    icon=":material/undo:",
                    disabled=st.session_state.get("up_body_prev") is None,
                    width="stretch",
                )

            if polish_clicked:
                current_text = st.session_state.get("up_body", "")
                with st.spinner(f"Merapikan format dengan {gemini_model}..."):
                    try:
                        polished = cv.polish_markdown_with_gemini(current_text, gemini_api_key, model=gemini_model)
                        st.session_state["up_body_prev"] = current_text
                        st.session_state["up_body"] = polished
                        st.rerun()
                    except Exception as exc:
                        st.error(f"Gagal memanggil Gemini API: {exc}", title="Error Gemini")

            if undo_clicked and st.session_state.get("up_body_prev") is not None:
                st.session_state["up_body"] = st.session_state["up_body_prev"]
                st.session_state["up_body_prev"] = None
                st.rerun()

            if view_mode == "Pratinjau bacaan":
                with st.container(border=True):
                    st.markdown(st.session_state.get("up_body", ""))
            else:
                st.session_state["up_body"] = st.text_area(
                    "Isi Markdown (bisa langsung disunting sebelum disimpan)",
                    value=st.session_state.get("up_body", ""),
                    height=600,
                )
        else:
            with st.container(border=True):
                st.subheader("Cara pakai cepat")
                st.markdown(
                    """
1. **Unggah file `.docx`** (dari Word) atau **`.md`** di panel kiri.
2. Pilih apakah ingin **memperbarui artikel yang sudah ada** (slug & URL tetap aman, versi lama otomatis di-*backup*) atau **menambah artikel baru**.
3. *(Opsional)* Masukkan **Gemini API Key** di sidebar kiri lalu klik **Rapikan format (Gemini)** agar paragraf, kutipan pasal, dan tabel lebih menarik tanpa mengubah substansi hukum.
4. Klik **Simpan ke website** — jika opsi *rebuild* dicentang, situs statis Astro langsung diperbarui otomatis.
                    """
                )


# ==============================================================================
# MODE 2: EDIT CEPAT ARTIKEL YANG SUDAH ADA
# ==============================================================================
elif mode == "Edit artikel yang ada":
    if not articles:
        st.warning("Belum ada artikel di `src/content/artikel/`.")
    else:
        labels = [
            f"#{a.number:02d} [{cv.STAGE_LABELS[a.stage]}] {a.title}" + (" (DRAFT)" if a.draft else "")
            for a in articles
        ]
        idx = st.selectbox("Pilih artikel untuk disunting", options=range(len(articles)), format_func=lambda i: labels[i])
        art = articles[idx]

        body_key = f"body_{art.slug}"
        prev_key = f"body_prev_{art.slug}"
        if body_key not in st.session_state:
            st.session_state[body_key] = art.body
        if prev_key not in st.session_state:
            st.session_state[prev_key] = None

        col_meta, col_editor = st.columns([1, 1.5], gap="large")
        with col_meta:
            with st.container(border=True):
                st.subheader(":material/edit_document: Metadata")
                e_title = st.text_input("Judul", value=art.title, key=f"title_{art.slug}")
                c1, c2 = st.columns(2)
                with c1:
                    e_num = st.number_input("Nomor urut", min_value=1, max_value=999, value=art.number, step=1, key=f"num_{art.slug}")
                with c2:
                    e_stage = st.selectbox(
                        "Tahap",
                        options=stage_ids,
                        index=stage_ids.index(art.stage),
                        format_func=lambda s: cv.STAGE_LABELS[s],
                        key=f"stg_{art.slug}",
                    )
                e_desc = st.text_area("Deskripsi SEO", value=art.description, height=90, key=f"desc_{art.slug}")
                e_draft = st.toggle("Draft (sembunyikan dari web)", value=art.draft, key=f"drf_{art.slug}")
                e_rebuild = st.checkbox("Rebuild Astro setelah simpan", value=True, key=f"reb_{art.slug}")

                if st.button("Simpan perubahan", type="primary", icon=":material/save:", width="stretch", key=f"save_{art.slug}"):
                    saved_path, _ = cv.save_article(
                        slug=art.slug,
                        title=e_title,
                        number=int(e_num),
                        stage=e_stage,
                        description=e_desc,
                        draft=e_draft,
                        body=st.session_state[body_key],
                    )
                    st.success(f"Perubahan tersimpan ke `{saved_path.name}`.", title="Tersimpan", icon=":material/check_circle:")
                    if e_rebuild:
                        with st.spinner("Menjalankan `npm run build`..."):
                            ok, out = cv.run_astro_build()
                        if ok:
                            st.success("Website selesai dibangun ulang.", icon=":material/rocket_launch:")
                        else:
                            st.error("Build gagal.")
                            st.code(out)

        with col_editor:
            eb1, eb2, eb3 = st.columns([1.3, 1.3, 0.7], vertical_alignment="bottom")
            with eb1:
                e_view = st.segmented_control(
                    "Tampilan",
                    options=["Edit Markdown", "Pratinjau"],
                    default="Edit Markdown",
                    label_visibility="collapsed",
                    key=f"view_{art.slug}",
                )
            with eb2:
                e_polish = st.button(
                    "Rapikan format (Gemini)",
                    icon=":material/auto_fix_high:",
                    disabled=not gemini_api_key.strip(),
                    width="stretch",
                    key=f"polish_{art.slug}",
                )
            with eb3:
                e_undo = st.button(
                    "Undo",
                    icon=":material/undo:",
                    disabled=st.session_state[prev_key] is None,
                    width="stretch",
                    key=f"undo_{art.slug}",
                )

            if e_polish:
                with st.spinner(f"Merapikan format dengan {gemini_model}..."):
                    try:
                        polished = cv.polish_markdown_with_gemini(
                            st.session_state[body_key], gemini_api_key, model=gemini_model
                        )
                        st.session_state[prev_key] = st.session_state[body_key]
                        st.session_state[body_key] = polished
                        st.rerun()
                    except Exception as exc:
                        st.error(f"Gagal memanggil Gemini API: {exc}", title="Error Gemini")

            if e_undo and st.session_state[prev_key] is not None:
                st.session_state[body_key] = st.session_state[prev_key]
                st.session_state[prev_key] = None
                st.rerun()

            if e_view == "Pratinjau":
                with st.container(border=True):
                    st.markdown(st.session_state[body_key])
            else:
                st.text_area(
                    "Isi artikel (Markdown)",
                    height=600,
                    key=body_key,
                )


# ==============================================================================
# MODE 3: DAFTAR ARTIKEL & BUILD WEBSITE
# ==============================================================================
else:
    c_stat1, c_stat2, c_stat3, c_btn = st.columns([1, 1, 1, 1.4], vertical_alignment="bottom")
    pub_count = sum(1 for a in articles if not a.draft)
    draft_count = sum(1 for a in articles if a.draft)
    with c_stat1:
        st.metric("Total artikel", len(articles))
    with c_stat2:
        st.metric("Tayang", pub_count)
    with c_stat3:
        st.metric("Draft", draft_count)
    with c_btn:
        if st.button("Rebuild website sekarang", type="primary", icon=":material/build:", width="stretch"):
            with st.spinner("Menjalankan `npm run build`..."):
                ok, out = cv.run_astro_build()
            if ok:
                st.success("Website berhasil dibangun ulang (`dist/` terbarui).", icon=":material/check_circle:")
            else:
                st.error("Build gagal.")
                st.code(out)

    rows = [
        {
            "No": a.number,
            "Tahap": cv.STAGE_LABELS[a.stage],
            "Judul": a.title,
            "Baca (mnt)": a.reading_minutes,
            "Status": "Draft" if a.draft else "Tayang",
            "File": f"{a.slug}.md",
        }
        for a in articles
    ]
    st.dataframe(rows, width="stretch", hide_index=True)
