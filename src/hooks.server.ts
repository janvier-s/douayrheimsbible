import type { Handle } from '@sveltejs/kit';

const CANONICAL_ORIGIN = 'https://thedouayrheims.com';
const PAGES_DEV_PROD_HOST = 'douayrheimsbible.pages.dev';

/**
 * Prevent Cloudflare Pages' *.pages.dev hostnames from being indexed as duplicate copies
 * of thedouayrheims.com:
 * - Production pages.dev alias → 301 redirect to canonical custom domain.
 * - Preview deployment subdomains (*.douayrheimsbible.pages.dev) → X-Robots-Tag: noindex.
 */
export const handle: Handle = async ({ event, resolve }) => {
	const host = event.url.hostname.toLowerCase();

	if (host === PAGES_DEV_PROD_HOST) {
		const target = `${CANONICAL_ORIGIN}${event.url.pathname}${event.url.search}`;
		return new Response(null, {
			status: 301,
			headers: { Location: target }
		});
	}

	const response = await resolve(event);

	if (host.endsWith('.pages.dev')) {
		const headers = new Headers(response.headers);
		headers.set('X-Robots-Tag', 'noindex, nofollow');
		return new Response(response.body, {
			status: response.status,
			statusText: response.statusText,
			headers
		});
	}

	return response;
};
