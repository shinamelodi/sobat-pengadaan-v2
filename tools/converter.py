"""Converter and file manager for Sobat Pengadaan Markdown articles."""
from __future__ import annotations

import datetime as dt
import io
import os
import re
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path

import docx
from docx.table import Table
from docx.text.hyperlink import Hyperlink
from docx.text.paragraph import Paragraph
from docx.text.run import Run

SITE_ROOT = Path(__file__).resolve().parent.parent
ARTIKEL_DIR = SITE_ROOT / "src" / "content" / "artikel"
BACKUP_DIR = Path(__file__).resolve().parent / ".backups"

STAGES = [
    ("dasar", "Dasar PBJ"),
    ("perencanaan", "Perencanaan"),
    ("persiapan", "Persiapan"),
    ("pemilihan", "Pemilihan"),
    ("evaluasi", "Evaluasi"),
    ("penyedia", "Untuk Penyedia"),
]
STAGE_IDS = [s[0] for s in STAGES]
STAGE_LABELS = dict(STAGES)

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
ACR = {
    a.upper(): a
    for a in (
        "HPS PPK PBJ RUP KAK LKPP SPSE LPSE PP PJ UMKM KBLI NIB SBU KSWP LDP LDK "
        "SSUK SSKK PA KPA APBN APBD PNS ASN TKDN BAST SPMK SPK SPP JDIH BPK BUMN "
        "BUMD UKPBJ NPWP PPN PPH OPD DIPA RKA TPK IKP HEA KP RKK IUJK TDP SIUP API KSO LOAN SE"
    ).split()
}
ACR.update({"SIRUP": "SiRUP", "E-PURCHASING": "E-Purchasing", "E-KATALOG": "e-Katalog", "K/L": "K/L"})
PROPER = {"perpres": "Perpres", "pokja": "Pokja", "perlem": "Perlem", "rp": "Rp", "anda": "Anda", "pasal": "Pasal", "indonesia": "Indonesia"}
SMALL = {"dan", "yang", "di", "ke", "dari", "untuk", "atau", "dalam", "pada", "bagi", "dengan", "oleh", "serta", "sebagai"}
CORE = re.compile(
    r"^(masalah|dasar aturan|penjelasan|contoh|kesalahan umum|kesalahan|cara menerapkan|checklist|kesimpulan|sumber referensi|referensi)\b",
    re.I,
)
HEADER_NOISE = re.compile(r"^(dokumen\s+\d+|artikel\s*#|nama file|format:|={5,}|-{5,}|_{5,})", re.I)
BOXES = {"□", "☐", "☑", "✓", "✔", "■", "[ ]", "[]", "❏"}


@dataclass
class Article:
    slug: str
    path: Path
    title: str
    number: int
    stage: str
    description: str
    reading_minutes: int
    draft: bool
    body: str


def slugify(text: str) -> str:
    s = re.sub(r"[^a-zA-Z0-9\s-]", "", text).strip().lower()
    s = re.sub(r"[\s_-]+", "-", s)
    return s or "artikel-baru"


def parse_markdown_file(path: Path) -> Article:
    raw = path.read_text(encoding="utf-8")
    title = path.stem.replace("-", " ").title()
    number = 99
    stage = "dasar"
    description = ""
    reading_minutes = 5
    draft = False
    body = raw

    m = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", raw, flags=re.S)
    if m:
        fm, body = m.group(1), m.group(2)
        for line in fm.splitlines():
            if ":" not in line:
                continue
            k, v = line.split(":", 1)
            k, v = k.strip(), v.strip().strip('"').strip("'")
            if k == "title":
                title = v
            elif k == "number":
                try:
                    number = int(v)
                except ValueError:
                    pass
            elif k == "stage" and v in STAGE_IDS:
                stage = v
            elif k == "description":
                description = v
            elif k == "readingMinutes":
                try:
                    reading_minutes = int(v)
                except ValueError:
                    pass
            elif k == "draft":
                draft = v.lower() == "true"

    return Article(
        slug=path.stem,
        path=path,
        title=title,
        number=number,
        stage=stage,
        description=description,
        reading_minutes=reading_minutes,
        draft=draft,
        body=body.strip() + "\n",
    )


def list_articles() -> list[Article]:
    if not ARTIKEL_DIR.exists():
        return []
    items = [parse_markdown_file(p) for p in sorted(ARTIKEL_DIR.glob("*.md"))]
    items.sort(key=lambda a: (a.number, a.slug))
    return items


def next_article_number(articles: list[Article]) -> int:
    if not articles:
        return 1
    return max(a.number for a in articles) + 1


def estimate_reading_minutes(body: str) -> int:
    return max(1, round(len(body.split()) / 200))


def extract_description(body: str, max_len: int = 158) -> str:
    paras = [x.strip() for x in body.split("\n\n")]
    seen_h = False
    cand = ""
    for x in paras:
        if x.startswith("#"):
            seen_h = True
            continue
        if seen_h and x and not x.startswith(("-", "1.", "|", "**", "*")) and len(x) > 60:
            cand = x
            break
    if not cand:
        for x in paras:
            if x and not x.startswith(("#", "-", "1.", "|")) and len(x) > 40:
                cand = x
                break
    s = re.sub(r"[\*\[\]_`]|\(https?://[^)]*\)", "", cand)
    s = re.sub(r"\s+", " ", s).strip()
    if len(s) <= max_len:
        return s
    return s[:max_len].rsplit(" ", 1)[0].rstrip(",;:—-") + "…"


def upgrade_perlkpp_3_2026(text: str) -> tuple[str, int]:
    """Update active references from revoked Peraturan LKPP 12/2021 to Peraturan LKPP 3/2026."""
    changes = 0
    out: list[str] = []
    for line in text.splitlines():
        orig = line
        if re.search(r"sejak\s+Perlem\s+LKPP\s+No\.\s*12\s*Tahun\s*2021", line, re.I):
            if "3 Tahun 2026" not in line:
                line = re.sub(
                    r"(sejak\s+Perlem\s+LKPP\s+No\.\s*12\s*Tahun\s*2021)",
                    r"\1 (dan berlanjut dalam Peraturan LKPP No. 3 Tahun 2026)",
                    line,
                    flags=re.I,
                )
        elif "mencabut peraturan lkpp no. 12 tahun 2021" not in line.lower():
            line = re.sub(
                r"Peraturan LKPP No\.\s*12 Tahun 2021\s*(?:—|-|tentang)\s*Pedoman Pelaksanaan PBJ(?:\s+Melalui Penyedia)?(?:\s*\(Lampiran[^)]*\))?",
                "Peraturan LKPP No. 3 Tahun 2026 tentang Pedoman Persiapan dan Pelaksanaan PBJ Melalui Penyedia (mencabut Peraturan LKPP No. 12 Tahun 2021; transisi diatur dalam SE Kepala LKPP No. 3 Tahun 2026)",
                line,
                flags=re.I,
            )
            if "mencabut Peraturan LKPP No. 12 Tahun 2021" not in line:
                line = re.sub(
                    r"Berdasarkan\s+(?:Lampiran\s+[IVX,\s]+(?:dan\s+[IVX]+\s+)?)?(?:Peraturan|Perlem)\s+LKPP\s+No\.\s*12\s*Tahun\s*2021(?:\s*\(?Lampiran[^.,\n)]*\)?)?",
                    "Berdasarkan Peraturan LKPP No. 3 Tahun 2026",
                    line,
                    flags=re.I,
                )
                line = re.sub(
                    r"Lampiran\s+[IVX/,\s]+(?:dan\s+[IVX]+\s+)?(?:Peraturan|Perlem)\s+LKPP\s+No\.\s*12\s*Tahun\s*2021",
                    "Peraturan LKPP No. 3 Tahun 2026",
                    line,
                    flags=re.I,
                )
                line = re.sub(
                    r"(?:Peraturan|Perlem)\s+LKPP\s+(?:No\.\s*12\s*Tahun\s*2021|12/2021)",
                    "Peraturan LKPP No. 3 Tahun 2026",
                    line,
                    flags=re.I,
                )
        if line != orig:
            changes += 1
        out.append(line)
    return "\n".join(out).strip() + "\n", changes


def _after_fix(s: str) -> str:
    s = re.sub(r"\banda\b", "Anda", s)
    s = re.sub(r"\bTender readiness checklist\b", "Tender Readiness Checklist", s)
    s = re.sub(r"\bMini kompetisi\b", "Mini Kompetisi", s)
    s = re.sub(r"^([A-Z])\.\s+([a-z])", lambda m: f"{m.group(1)}. {m.group(2).upper()}", s)
    return s


def _fix_case(s: str, mode: str = "sentence") -> str:
    letters = [c for c in s if c.isalpha()]
    if not letters:
        return s
    if not (s == s.upper() or s == s.lower()):
        return _after_fix(s)
    out: list[str] = []
    first = True
    for tok in re.split(r"(\s+)", s):
        if not tok.strip():
            out.append(tok)
            continue
        core = re.sub(r"[^\w/&-]", "", tok)
        up = core.upper()
        low = tok.lower()
        if up in ACR:
            out.append(tok.replace(core, ACR[up]) if core else tok)
        elif re.fullmatch(r"\d+[A-Za-z]*|[A-Za-z]+\d+", core):
            out.append(tok)
        elif core.lower() in PROPER:
            out.append(tok.replace(core, PROPER[core.lower()]) if core in tok else low)
        elif mode == "title":
            if core.lower() in SMALL and not first:
                out.append(low)
            else:
                out.append(re.sub(r"(^|[/(])([a-z])", lambda m: m.group(1) + m.group(2).upper(), low))
        else:
            out.append(low[:1].upper() + low[1:] if first else low)
        first = False
    r = "".join(out)
    r = re.sub(r":\s+([a-z])", lambda m: ": " + m.group(1).upper(), r)
    return _after_fix(r)


def _num_formats(doc: docx.Document) -> dict[str, str]:
    fmt: dict[str, str] = {}
    try:
        root = doc.part.numbering_part.element
    except Exception:
        return fmt
    absn: dict[str, str] = {}
    for a in root.findall(W + "abstractNum"):
        lvl = a.find(W + "lvl")
        nf = "bullet"
        if lvl is not None and lvl.find(W + "numFmt") is not None:
            nf = lvl.find(W + "numFmt").get(W + "val") or "bullet"
        absn[a.get(W + "abstractNumId")] = nf
    for n in root.findall(W + "num"):
        fmt[n.get(W + "numId")] = absn.get(n.find(W + "abstractNumId").get(W + "val"), "bullet")
    return fmt


def _para_md(p: Paragraph) -> str:
    items = []
    allbold = True
    for it in p.iter_inner_content():
        if isinstance(it, Hyperlink):
            if it.text.strip():
                items.append(("link", it.text, it.url or ""))
        elif isinstance(it, Run) and it.text:
            items.append(("run", it.text, (bool(it.bold), bool(it.italic))))
            if it.text.strip() and not it.bold:
                allbold = False
    parts = []
    for r in items:
        if r[0] == "link":
            parts.append(f"[{r[1].strip()}]({r[2]})" if r[2] else r[1])
        else:
            t, (b, i) = r[1], r[2]
            if t.strip() and not allbold and (b or i):
                lead = " " if t.startswith(" ") else ""
                trail = " " if t.endswith(" ") else ""
                c = t.strip()
                c = f"***{c}***" if (b and i) else (f"**{c}**" if b else f"*{c}*")
                t = lead + c + trail
            parts.append(t)
    s = "".join(parts).replace("\xa0", " ")
    s = re.sub(r"[ \t]+", " ", s)
    s = re.sub(r" ?\n ?", "\n", s).strip()
    return re.sub(r"\*\*\s*\*\*", "", s)


def _cap_ratio(plain: str) -> float:
    words = [w for w in re.findall(r"[A-Za-zÀ-ÿ][\w'’-]*", plain) if len(w) > 3 and w.lower() not in SMALL]
    if not words:
        return 0.0
    return sum(1 for w in words if w[0].isupper()) / len(words)


def convert_docx_bytes(data: bytes, fallback_title: str = "Artikel Baru") -> tuple[str, str]:
    """Convert uploaded .docx bytes into (title, markdown_body)."""
    doc = docx.Document(io.BytesIO(data))
    fm = _num_formats(doc)
    blocks: list = []
    for ch in doc.element.body.iterchildren():
        tag = ch.tag.split("}")[1]
        if tag == "p":
            t = _para_md(Paragraph(ch, doc))
            if not t:
                continue
            np_ = ch.find(".//" + W + "numPr")
            if np_ is not None and np_.find(W + "numId") is not None:
                nid = np_.find(W + "numId").get(W + "val")
                lv = np_.find(W + "ilvl")
                blocks.append(["li", nid, int(lv.get(W + "val")) if lv is not None else 0, fm.get(nid, "bullet"), t])
            else:
                blocks.append(["p", t])
        elif tag == "tbl":
            tb = Table(ch, doc)
            rows = []
            for r in tb.rows:
                seen, cells = set(), []
                for c in r.cells:
                    if id(c._tc) in seen:
                        continue
                    seen.add(id(c._tc))
                    cell_txt = " / ".join(x.text.strip() for x in c.paragraphs if x.text.strip())
                    cells.append(cell_txt.replace("|", "\\|").replace("\n", " / ").strip())
                rows.append(cells)
            blocks.append(["table", rows])

    def plain_of(t: str) -> str:
        return re.sub(r"^#+\s*", "", t).strip("* ").strip()

    while blocks and blocks[0][0] == "p" and (
        HEADER_NOISE.match(plain_of(blocks[0][1])) or re.fullmatch(r"[\*=_\- ]{3,}", blocks[0][1])
    ):
        blocks.pop(0)

    title_raw = plain_of(blocks.pop(0)[1]) if blocks and blocks[0][0] == "p" else fallback_title
    title = (
        _fix_case(title_raw, "title")
        if (title_raw == title_raw.upper() or title_raw == title_raw.lower())
        else re.sub(r"(^|[/(])([a-z])", lambda m: m.group(1) + m.group(2).upper(), title_raw)
    )

    while blocks and blocks[0][0] == "p" and plain_of(blocks[0][1]).lower().startswith("memahami aturan, memudahkan"):
        blocks.pop(0)

    merged: list = []
    i = 0
    while i < len(blocks):
        b = blocks[i]
        if b[0] == "li" and b[4].strip() in BOXES and i + 1 < len(blocks) and blocks[i + 1][0] == "p":
            merged.append(["li", "CHK", 0, "check", blocks[i + 1][1]])
            i += 2
            continue
        if b[0] == "li" and b[4].strip()[:1] in BOXES and len(b[4].strip()) > 2:
            merged.append(["li", "CHK", 0, "check", b[4].strip()[1:].strip()])
            i += 1
            continue
        merged.append(b)
        i += 1
    blocks = merged

    out: list = []
    level = 1
    n = len(blocks)
    for idx, b in enumerate(blocks):
        k = b[0]
        if k == "p":
            t = b[1]
            plain = plain_of(t)
            nxt = blocks[idx + 1] if idx + 1 < n else None
            m = re.match(r"^(#+)\s*(.*)", t)
            if re.fullmatch(r"\**[-_=]{3,}\**", t):
                continue
            if re.match(r"^sobat pengadaan\s*[—-]\s*memahami aturan", plain, re.I):
                continue
            is_caps = plain == plain.upper() and len([c for c in plain if c.isalpha()]) >= 4 and len(plain) < 140 and not plain.endswith(".")
            if m:
                lv = max(2, min(len(m.group(1)), 4))
                out.append(("h", lv, _fix_case(plain_of(m.group(2)), "sentence")))
                level = 2 if lv == 2 else level
            elif CORE.match(plain) and len(plain) < 130 and not plain.endswith(":") and (":" in plain or is_caps or len(plain.split()) <= 4):
                out.append(("h", 2, _fix_case(plain, "sentence")))
                level = 2
            elif is_caps:
                out.append(("h", 3, _fix_case(plain, "sentence")))
                level = 3
            elif re.match(r"^langkah \d+", plain, re.I) and len(plain) < 110:
                out.append(("h", min(level + 1, 4), plain))
            elif re.match(r"^\d+\.\s", plain) and len(plain) <= 110 and nxt and nxt[0] == "p" and not plain.endswith("."):
                out.append(("h", 4, plain))
            elif (
                len(plain) <= 80
                and not plain.endswith((".", ":", ";", ",", "?"))
                and 1 < len(plain.split()) <= 10
                and nxt is not None
                and nxt[0] in ("p", "li", "table")
                and not re.search(r"[=≤≥<>→×%]|Rp\d|\d{2,}", plain)
                and _cap_ratio(plain) >= 0.75
                and not plain.startswith(('"', "“", "-", "•"))
            ):
                out.append(("h", min(level + 1, 4), plain))
            elif len(plain) <= 90 and plain.startswith(('"', "“")) and plain.endswith(('"', "”")) and nxt and nxt[0] == "p" and len(nxt[1]) > 60:
                out.append(("h", 4, plain.strip('"“”')))
            elif len(plain) <= 70 and t.endswith(":") and nxt and nxt[0] == "li":
                out.append(("p", t if t.startswith("**") else f"**{plain}**"))
            else:
                out.append(("p", t.replace("\n", "  \n")))
        elif k == "li":
            txt = b[4]
            if txt == txt.upper() and len([c for c in txt if c.isalpha()]) >= 4:
                txt = _fix_case(txt, "sentence")
            out.append(("li", b[1], b[2], b[3], txt))
        else:
            rows = b[1]
            if not rows:
                continue
            w = max(len(r) for r in rows)
            rows = [r + [""] * (w - len(r)) for r in rows]
            tbl = ["| " + " | ".join(rows[0]) + " |", "| " + " | ".join(["---"] * w) + " |"] + [
                "| " + " | ".join(r) + " |" for r in rows[1:]
            ]
            out.append(("table", "\n".join(tbl)))

    md: list[str] = []
    last_nid = None
    cnt = 0
    for it in out:
        if it[0] == "li":
            _, nid, lvl, nf, txt = it
            if last_nid != nid:
                if md and md[-1] != "":
                    md.append("")
                cnt = 0
            cnt += 1
            ind = "  " * lvl
            txt = txt.replace("\n", "  \n" + ind + "  ")
            if nf == "check":
                md.append(f"{ind}- [ ] {txt}")
            else:
                marker = f"{cnt}." if nf in ("decimal", "lowerLetter", "upperLetter", "lowerRoman", "upperRoman") else "-"
                md.append(f"{ind}{marker} {txt}")
            last_nid = nid
        else:
            if md and md[-1] != "":
                md.append("")
            md.append("#" * it[1] + " " + it[2] if it[0] == "h" else it[1])
            last_nid = None
    return title, "\n".join(md).strip() + "\n"


def save_article(
    *,
    slug: str,
    title: str,
    number: int,
    stage: str,
    description: str,
    draft: bool,
    body: str,
) -> tuple[Path, Path | None]:
    """Write article Markdown file with automatic backup if overwriting."""
    ARTIKEL_DIR.mkdir(parents=True, exist_ok=True)
    target = ARTIKEL_DIR / f"{slugify(slug)}.md"
    backup_path: Path | None = None

    if target.exists():
        BACKUP_DIR.mkdir(parents=True, exist_ok=True)
        stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
        backup_path = BACKUP_DIR / f"{target.stem}-{stamp}.md"
        shutil.copy2(target, backup_path)

    clean_title = title.strip().replace('"', "'")
    clean_desc = (description.strip() or extract_description(body)).replace('"', "'")
    reading_minutes = estimate_reading_minutes(body)

    content = "\n".join(
        [
            "---",
            f'title: "{clean_title}"',
            f"number: {int(number)}",
            f"stage: {stage}",
            f'description: "{clean_desc}"',
            f"readingMinutes: {reading_minutes}",
            f"draft: {'true' if draft else 'false'}",
            "---",
            "",
            body.strip(),
            "",
        ]
    )
    target.write_text(content, encoding="utf-8", newline="\n")
    return target, backup_path


def run_astro_build() -> tuple[bool, str]:
    """Run `npm run build` in the Astro project root."""
    npm_cmd = "npm.cmd" if os.name == "nt" else "npm"
    proc = subprocess.run(
        [npm_cmd, "run", "build"],
        cwd=str(SITE_ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=90,
    )
    output = (proc.stdout or "") + ("\n" + proc.stderr if proc.stderr else "")
    return proc.returncode == 0, output.strip()


POLISH_SYSTEM_PROMPT = """Anda adalah editor tata letak (copy-editor) profesional untuk media edukasi Pengadaan Barang/Jasa Pemerintah (Sobat Pengadaan).

ATURAN MUTLAK (TIDAK BOLEH DILANGGAR):
1. DILARANG mengubah, menambah, mengurangi, atau menafsirkan ulang substansi hukum, nomor pasal, nomor Perpres/Peraturan LKPP/SE, angka batas nilai (Rp), persentase, rumus, atau fakta regulasi.
2. Pertahankan seluruh URL/tautan Markdown `[teks](url)` persis seperti aslinya.
3. Pertahankan seluruh item checklist dalam format `- [ ] ...` agar tetap interaktif di website.

TUGAS ANDA (HANYA MERAPIKAN FORMAT & KETERBACAAN):
1. Pecah paragraf yang terlalu panjang menjadi paragraf ringkas (2-4 kalimat) agar nyaman dibaca di layar.
2. Gunakan blockquote (`>`) untuk kutipan definisi resmi dari peraturan, catatan penting, atau peringatan kunci agar menonjol secara visual.
3. Jika ada perbandingan atau daftar berpasangan yang jelas lebih mudah dipindai sebagai tabel, ubah menjadi tabel Markdown (`| ... |`) tanpa menghilangkan satu pun informasi.
4. Gunakan cetak tebal (`**...**`) secara hemat dan selektif pada istilah kunci atau inti poin.
5. Rapikan hierarki heading (`##` untuk bagian utama seperti Masalah, Dasar Aturan, Penjelasan, Contoh, Kesalahan Umum, Cara Menerapkan, Checklist, Kesimpulan, Sumber Referensi; `###` untuk subbagian).
6. Keluarkan HANYA teks Markdown hasil rapikan tanpa pembungkus blok kode ```markdown dan tanpa kata pengantar/penutup."""


def polish_markdown_with_gemini(
    markdown_body: str,
    api_key: str,
    model: str = "gemini-3.5-flash-lite",
) -> str:
    """Polish Markdown formatting using Gemini API without altering legal substance."""
    if not api_key or not api_key.strip():
        raise ValueError("Gemini API Key belum diisi.")

    from google import genai
    from google.genai import types

    client = genai.Client(api_key=api_key.strip())
    response = client.models.generate_content(
        model=model,
        contents=markdown_body,
        config=types.GenerateContentConfig(
            system_instruction=POLISH_SYSTEM_PROMPT,
            temperature=0.15,
        ),
    )
    text = (response.text or "").strip()
    if not text:
        raise RuntimeError("Gemini mengembalikan respons kosong.")

    # Strip accidental code fence wrapper if present
    text = re.sub(r"^```(?:markdown|md)?\s*\n", "", text, flags=re.I)
    text = re.sub(r"\n```\s*$", "", text)
    return text.strip() + "\n"

