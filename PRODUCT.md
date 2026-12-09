# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Stack

Astro (static output), Markdown content collection for articles. Chosen by the owner in the grill-me interview (recommendation accepted). WordPress remains possible later; not required. Deploy target undecided (domain: sobatpengadaan.id).

## Users

Primary: Penyedia/PJ, e.g. a procurement/administration staff member at a provider company, aged roughly 25-40, preparing tender documents. Fears a missed document, is confused by requirements, has no time to read long regulations. Their need, in their words: "Saya tidak butuh kuliah PBJ 100 halaman. Saya ingin tahu apa yang harus saya lakukan dan apa yang harus saya cek."

Secondary readers: PPK, Pokja Pemilihan, Pejabat Pengadaan (PP), UMKM owners starting to join government procurement, people learning PBJ.

Arrive mostly from Google search for a specific question, then read one article.

## Product Purpose

Sobat Pengadaan is an independent educational site about Pengadaan Barang/Jasa Pemerintah (PBJ) in Indonesia. It turns regulation into practical understanding: what the rule is, what it means, how it is applied, common mistakes, what to check.

Success at launch: a visitor understands within seconds who Sobat Pengadaan is and why it is needed, and can reach and comfortably read the article they came for. Selling and lead capture are deferred.

## Positioning

A learning place that translates PBJ rules into practical understanding, not a blog that copies or summarizes regulations. Every article follows: Masalah, Dasar Aturan, Penjelasan, Contoh, Kesalahan Umum, Cara Menerapkan. Brand DNA: Pengetahuan, Tindakan, Tools.

Why it is needed: PBJ is layered and confusing; the site helps people find where they stand in the procurement path and what applies to them.

## Operating Context

Content authority is the owner's prepared articles (about 29 .docx files in `F:\New folder (3)\Artikel`), already written against the current rules: Perpres 16/2018 as amended by Perpres 12/2021 and Perpres 46/2025 (second amendment, in force since 30 April 2025). The old regulation is not void; only the changed provisions differ. Articles also cite Peraturan LKPP 11/2021, 12/2021, 2/2026 and Keputusan Kepala LKPP 93/2025.

Readers use office laptops and phones, often mid-task.

## Capabilities and Constraints

- Publish existing articles as web pages; convert .docx to Markdown without changing legal substance.
- Article #13 (Perbedaan HPS dan Harga Penawaran) does not exist yet and is skipped. Duplicates (two files numbered 21; two versions of the mini kompetisi article) await the owner's choice.
- In-article calls to action to downloads/products that do not exist yet are replaced on the web by related reading and an email "notify me of new articles" prompt. Replacements are logged so they can be restored.
- Performance: static, minimal JavaScript, self-hosted fonts (max two families), home page under roughly 150 KB, Lighthouse 95+, readable on mobile. Core navigation must work without JavaScript.
- No demo data of any kind, no invented achievements, testimonials, counters, customers, prices, or product claims.
- The owner is a civil servant (PNS). The site shows no name, photo, position, or agency. It states independence: not a consultant, not a provider agent, no non-public or internal government information, no promise of winning tenders.
- Legal references must be verified against official sources (JDIH LKPP, JDIH BPK) before they are added; never carry over illustrative article references from v1.
- Language: Indonesian. Tone: santai + formal, professional but not stiff.

## Brand Commitments

- Name: Sobat Pengadaan. Domain: sobatpengadaan.id.
- Tagline: "Memahami Aturan, Memudahkan Pengadaan." (the "Menudahkan" typo in the supplied logo is corrected.)
- Logo: the owner supplied a mark (document with speech bubble, slate and gold). The owner released the logo and palette for redesign to suit the site's character; the resume's navy/teal/gold is a starting point, not binding.
- Must not look like a government portal. Elegant, formal, clean. Must not follow common AI-generated template looks (owner's explicit request).

## Evidence on Hand

Real: the ~29 prepared articles, the logo files in `F:\New folder (3)\Logo`, the resume and brief files. Absent and must not be fabricated: traffic, users, testimonials, product screenshots, prices, achievements.

## Product Principles

1. Content is the product; the interface exists so a reader reaches and finishes the right article fast.
2. Accuracy over cleverness: regulation text and references are never invented or altered.
3. Say only what is true today; promise nothing that does not exist yet.
4. Independence is visible: educational, public sources, no insider claim.
5. Fast and calm: no heavy effects; every interaction works with a keyboard and on a phone.

## Accessibility & Inclusion

Readable at body measure on phones and laptops, WCAG AA contrast, keyboard operable, reduced-motion respected, no content hidden behind scripts.
