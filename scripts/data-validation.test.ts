import { describe, expect, it } from 'vitest';
import { validateData } from './data-validation';

describe('JSON data sidecars', () => {
	it('match their schemas and reference real verses and offsets', () => {
		expect(validateData().join('\n')).toBe('');
	});
});
