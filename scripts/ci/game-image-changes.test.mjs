import { test } from 'node:test';
import assert from 'node:assert/strict';
import { gameImages } from './game-image-changes.mjs';
test('standalone app only builds its image', () => assert.deepEqual(gameImages(['_src/season-walk/server.mjs', '_src/season-walk/public/world.mjs']), ['season-walk']));
test('mixed public game and standalone changes preserve all affected builds', () => assert.deepEqual(gameImages(['_src/season-walk/server.mjs','woodland-haven/model.mjs', 'catalog.json']), ['portal-fe','season-walk','woodland']));
test('public metadata still rebuilds the public hosts', () => assert.deepEqual(gameImages(['publication.json']), ['portal-fe','woodland']));
test('empty changes do not build images', () => assert.deepEqual(gameImages(['']), []));
