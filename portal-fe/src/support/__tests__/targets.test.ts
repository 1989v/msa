import { describe, expect, it } from 'vitest';
import { analyses, currentSupportTarget, gamePages, safeSupportTarget, supportHref } from '../targets';

describe('support target allowlist', () => {
  it('shows deferred review without a model availability status', () => {
    expect(analyses.REVIEW_PENDING).toBe('검토 대기');
    expect(Object.keys(analyses).some(code => code.includes('MODEL'))).toBe(false);
  });
  it('rejects unknown and inherited query keys and cross-service game targets', () => {
    expect(safeSupportTarget('constructor', 'toString')).toEqual({ service: 'portal', page: 'service' });
    expect(safeSupportTarget('place', 'game:landslide')).toEqual({ service: 'place', page: 'service' });
    expect(safeSupportTarget('game', 'https://private.example/path')).toEqual({ service: 'game', page: 'service' });
    expect(safeSupportTarget('game', 'game:landslide')).toEqual({ service: 'game', page: 'game:landslide' });
  });
  it('keeps private games out of public options and links', () => {
    expect(gamePages).not.toContain('game:deep-night');
    expect(supportHref('/games/deep-night/index.html', 'game.1989v.com')).not.toContain('deep-night');
  });
  it('maps known production and local routes to registered presets only', () => {
    expect(currentSupportTarget('/games/landslide', 'localhost')).toEqual({ service: 'game', page: 'game:landslide' });
    expect(currentSupportTarget('/en/attractions/123', 'place.1989v.com')).toEqual({ service: 'place', page: 'detail' });
    expect(currentSupportTarget('/search', 'place.1989v.com')).toEqual({ service: 'place', page: 'search' });
    expect(currentSupportTarget('/quant/strategies', 'localhost')).toEqual({ service: 'quant', page: 'detail' });
    expect(currentSupportTarget('/', '1989v.com')).toEqual({ service: 'portal', page: 'home' });
    expect(currentSupportTarget('/constructor/secrets', 'game.evil.example')).toEqual({ service: 'portal', page: 'service' });
  });
  it('never includes arbitrary paths, query contents or fragments in support links', () => {
    expect(supportHref('/private/person@example.com?token=secret#info', '1989v.com')).toBe('/support?service=portal&page=service');
  });
});
