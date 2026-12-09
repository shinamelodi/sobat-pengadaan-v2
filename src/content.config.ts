import { defineCollection } from 'astro:content';
import { glob } from 'astro/loaders';
import { z } from 'astro/zod';

const artikel = defineCollection({
  loader: glob({ pattern: '*.md', base: './src/content/artikel' }),
  schema: z.object({
    title: z.string(),
    number: z.number(),
    stage: z.enum(['dasar', 'perencanaan', 'persiapan', 'pemilihan', 'evaluasi', 'penyedia']),
    description: z.string(),
    readingMinutes: z.number(),
    draft: z.boolean().default(false),
  }),
});

export const collections = { artikel };
