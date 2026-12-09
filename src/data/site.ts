export const STAGES = [
  { id: 'dasar', name: 'Dasar PBJ', note: 'Mengenal PBJ, tahapannya, dan siapa saja pelakunya.' },
  { id: 'perencanaan', name: 'Perencanaan', note: 'Kebutuhan, RUP, spesifikasi teknis, dan KAK.' },
  { id: 'persiapan', name: 'Persiapan', note: 'HPS, rancangan kontrak, persiapan pengadaan PPK, dan persiapan pemilihan oleh Pokja.' },
  { id: 'pemilihan', name: 'Pemilihan', note: 'Tender, pengadaan langsung, e-purchasing, mini kompetisi, dan seleksi.' },
  { id: 'evaluasi', name: 'Evaluasi', note: 'Evaluasi administrasi, teknis, harga, dan kualifikasi, serta sebab penawaran gugur.' },
  { id: 'penyedia', name: 'Untuk Penyedia', note: 'Cek kesiapan, dokumen, dan kesalahan umum sebelum mengikuti tender.' },
] as const;

export type StageId = (typeof STAGES)[number]['id'];

export const stageName = (id: string) => STAGES.find((s) => s.id === id)?.name ?? id;

export const SITE = {
  name: 'Sobat Pengadaan',
  domain: 'sobatpengadaan.id',
  url: 'https://sobatpengadaan.id',
  tagline: 'Memahami Aturan, Memudahkan Pengadaan.',
  description:
    'Media edukasi Pengadaan Barang/Jasa Pemerintah (PBJ): dasar aturan, penjelasan sederhana, contoh, dan cara menerapkannya.',
};
