import { describe, it, expect } from 'vitest';
import { GET } from '../../src/routes/sitemap.xml/+server';

describe('sitemap.xml', () => {
	it('omits Church Fathers chapters with zero commentary entries and includes populated ones', async () => {
		const res = GET();
		const xml = await res.text();

		// Empty patristic chapters (totalEntries === 0) render with noindex, follow
		expect(xml).not.toContain('https://thedouayrheims.com/fathers/ecclesiasticus/33</loc>');
		expect(xml).not.toContain('https://thedouayrheims.com/fathers/ecclesiasticus/24</loc>');
		expect(xml).not.toContain('https://thedouayrheims.com/fathers/ecclesiasticus/28</loc>');
		expect(xml).not.toContain('https://thedouayrheims.com/fathers/tobias/11</loc>');

		// Populated patristic chapters stay in the sitemap
		expect(xml).toContain('https://thedouayrheims.com/fathers/numbers/15</loc>');
		expect(xml).toContain('https://thedouayrheims.com/fathers/genesis/1</loc>');

		// Sitemap focuses on differentiated content (ODR, Haydock, Fathers, Articles)
		expect(xml).toContain('https://thedouayrheims.com/odr/genesis/1</loc>');
		expect(xml).toContain('https://thedouayrheims.com/haydock/genesis/1</loc>');
		expect(xml).toContain('https://thedouayrheims.com/articles/douay-rheims-vs-challoner</loc>');
		expect(xml).not.toContain('https://thedouayrheims.com/kjv/genesis/1</loc>');
		expect(xml).not.toContain('https://thedouayrheims.com/vul/genesis/1</loc>');
	});
});
