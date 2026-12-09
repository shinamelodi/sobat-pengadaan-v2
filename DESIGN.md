# DESIGN.md — Sobat Pengadaan v2 (`sobatpengadaan.id`)

## 1. Visual World: Baris Pengumuman
- **Concept:** Inspired by newspaper procurement/auction announcement columns (*kolom pengumuman lelang*), inverted from stiff bureaucracy into a calm, scannable educational reference.
- **Ground & Ink:** Cool newsprint off-white (`#F3F5F6`), deep slate ink from the logo (`#304050` / `#1B2832`), hairline rules (`#C2CBD2`), and a single gold highlighter gesture (`#C09040` / `rgba(192, 144, 64, 0.42)`).
- **Signature Gesture:** The *stabilo* (gold highlighter sweep on hover/focus and active stage headings), paired with double-rule mastheads and crisp 1px column rules.
- **Anti-Patterns Refused:** No split-hero mockup cards, no equal icon+text card grids, no gradients/glassmorphism/glows, no eyebrow kickers or decorative `01/02/03` labels, no fake counters/testimonials, no government-portal clutter.

## 2. Color Tokens
| Token | Hex / Value | Role |
| :--- | :--- | :--- |
| `--paper` | `#f3f5f6` | Page ground (cool newsprint white) |
| `--paper-2` | `#e8edf0` | Subtle secondary tint |
| `--white` | `#ffffff` | Inputs and interactive checkboxes |
| `--ink` | `#1b2832` | Primary body copy |
| `--slate` | `#304050` | Brand slate (from logo), headings, borders, dark action block & footer |
| `--slate-soft` | `#526577` | Secondary metadata, reading time, notes |
| `--gold` | `#c09040` | Brand gold (from logo), focus ring, accent underline |
| `--gold-ink` | `#75531a` | Accessible dark-gold text on light paper (WCAG AA) |
| `--stabilo` | `rgba(192, 144, 64, 0.42)` | Gold highlighter fill |
| `--rule` | `#c2cbd2` | Column and row hairline rules |

## 3. Typography (Self-Hosted)
- **Display & UI (`--display`):** `Archivo Narrow` (self-hosted WOFF2, uppercase condensed headings, `line-height: 0.95–1.08`, tabular numbers for article indices).
- **Reading Body (`--text`):** `Source Serif 4` (self-hosted WOFF2, `1.0625rem`, `line-height: 1.65`, body measure `44rem` / ~65ch).

## 4. Architecture & Performance
- **Framework:** Astro 7 (100% static HTML output, inline stylesheets, automatic sitemap).
- **Progressive Enhancement:** Stage anchor navigation (`#dasar`..`#penyedia`) and reading pages work completely without JavaScript. Minimal client JS enhances live keyword filtering on the home board and localStorage-persisted interactive checklists inside articles.
- **Logo:** Redrawn as a crisp inline SVG (`public/logo.svg` & `src/components/Logo.astro`) faithful to the owner's document + speech-bubble mark, with the tagline typo ("Menudahkan" → "Memudahkan") corrected.
