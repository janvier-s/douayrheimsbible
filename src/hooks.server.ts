import type { Handle } from '@sveltejs/kit';

const CANONICAL_ORIGIN = 'https://thedouayrheims.com';
const PAGES_DEV_PROD_HOST = 'douayrheimsbible.pages.dev';

// adapter-cloudflare caches any Worker response that carries a Cache-Control
// header in its Cache API (see files/worker.js). HTML pages had none or
// max-age=0, so every page view ran SvelteKit. Keep the browser copy short so
// a deploy is picked up quickly, while the edge keeps it for a day. The deploy
// workflow purges the whole zone cache after each build.
const HTML_CACHE_CONTROL = 'public, max-age=300, s-maxage=86400';

function withHtmlCacheHeader(request: Request, response: Response): Response {
	if (request.method !== 'GET') return response;
	if (response.status !== 200) return response;
	if (!(response.headers.get('content-type') ?? '').startsWith('text/html')) return response;
	if (response.headers.has('set-cookie')) return response;

	const current = response.headers.get('cache-control') ?? '';
	if (/private|no-store/i.test(current)) return response;
	if (current === HTML_CACHE_CONTROL) return response;

	const headers = new Headers(response.headers);
	headers.set('cache-control', HTML_CACHE_CONTROL);
	return new Response(response.body, {
		status: response.status,
		statusText: response.statusText,
		headers
	});
}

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

	let response = await resolve(event);

	if (host.endsWith('.pages.dev')) {
		const headers = new Headers(response.headers);
		headers.set('X-Robots-Tag', 'noindex, nofollow');
		response = new Response(response.body, {
			status: response.status,
			statusText: response.statusText,
			headers
		});
	}

	return withHtmlCacheHeader(event.request, response);
};
