/** Browser trust boundary; scripted events never authorize a paid map. */
export const isTrustedMapActivation = (event: { isTrusted: boolean }): boolean => event.isTrusted;
