import type { Plugin } from 'vite';
export function sceneAssets(directory: string): { id: string; bytes: Uint8Array; url: string }[];
export function tourMapAssets(): Plugin;
