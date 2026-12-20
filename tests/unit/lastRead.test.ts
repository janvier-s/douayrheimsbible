import { describe, it, expect, beforeEach, vi } from 'vitest';
import { saveLastRead, getLastRead } from '$lib/stores/lastRead';

beforeEach(() => {
	localStorage.clear();
	vi.stubGlobal('location', { pathname: '/odr/isaie/22' });
});

describe('last read position', () => {
	it('round-trips an ODR chapter', () => {
		saveLastRead({ routeBase: '/odr', bookSlug: 'isaie', chapter: 22 });
		expect(getLastRead()).toEqual({ routeBase: '/odr', bookSlug: 'isaie', chapter: 22 });
	});

	it('ignores the homepage embedded reader and non-ODR translations', () => {
		vi.stubGlobal('location', { pathname: '/' });
		saveLastRead({ routeBase: '/odr', bookSlug: 'genesis', chapter: 1 });
		expect(getLastRead()).toBeNull();
		vi.stubGlobal('location', { pathname: '/haydock/psalms/1' });
		saveLastRead({ routeBase: '/haydock', bookSlug: 'psalms', chapter: 1 });
		expect(getLastRead()).toBeNull();
	});

	it('rejects corrupt or unsafe stored values', () => {
		for (const bad of [
			'not json',
			'{"routeBase":"/odr","bookSlug":"../x","chapter":1}',
			'{"routeBase":"/odr","bookSlug":"a","chapter":0}'
		]) {
			localStorage.setItem('last-read', bad);
			expect(getLastRead()).toBeNull();
		}
	});
});
