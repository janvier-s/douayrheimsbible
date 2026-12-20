/**
 * "Continue where you left off": the last chapter read, kept in this browser's
 * localStorage only. Nothing is sent anywhere.
 */
const KEY = 'last-read';

export interface LastRead {
	routeBase: string;
	bookSlug: string;
	chapter: number;
}

export function saveLastRead(pos: LastRead): void {
	// The homepage embeds a reader at Genesis 1; that is not the reader's own choice.
	if (typeof localStorage === 'undefined' || location.pathname === '/') return;
	if (pos.routeBase !== '/odr') return;
	try {
		localStorage.setItem(KEY, JSON.stringify(pos));
	} catch {
		/* storage full or blocked */
	}
}

export function getLastRead(): LastRead | null {
	if (typeof localStorage === 'undefined') return null;
	try {
		const v = JSON.parse(localStorage.getItem(KEY) ?? 'null');
		if (
			v &&
			v.routeBase === '/odr' &&
			typeof v.bookSlug === 'string' &&
			/^[a-z0-9-]+$/.test(v.bookSlug) &&
			Number.isInteger(v.chapter) &&
			v.chapter > 0
		) {
			return v as LastRead;
		}
	} catch {
		/* corrupt value */
	}
	return null;
}
