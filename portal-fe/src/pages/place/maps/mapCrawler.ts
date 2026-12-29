/** Self-identified crawlers never receive either map provider. */
export const isCrawler = (userAgent: string) => /bot\b|crawler|spider|yeti|slurp|headless|lighthouse|meta-external|webindexer|facebookexternalhit|\(compatible;/i.test(userAgent);
