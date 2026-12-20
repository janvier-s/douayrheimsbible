import { describe, it, expect } from 'vitest';
import { resolveBookSlugAlias } from '../../src/lib/data/books';

describe('resolveBookSlugAlias', () => {
	it('maps legacy and modern slugs to canonical ones', () => {
		expect(resolveBookSlugAlias('isaias')).toBe('isaie');
		expect(resolveBookSlugAlias('jeremias')).toBe('jeremie');
		expect(resolveBookSlugAlias('malachias')).toBe('malachie');
		expect(resolveBookSlugAlias('malachi')).toBe('malachie');
		expect(resolveBookSlugAlias('song-of-songs')).toBe('canticle-of-canticles');
	});
	it('returns undefined for canonical or unknown slugs', () => {
		expect(resolveBookSlugAlias('isaie')).toBeUndefined();
		expect(resolveBookSlugAlias('genesis')).toBeUndefined();
		expect(resolveBookSlugAlias('zzz')).toBeUndefined();
	});
});
