// Backward-compatible offline release check. Normal builds generate resources automatically.
import { generatePublications } from '../portal-fe/scripts/game-publication.mjs';
generatePublications();
console.log('Game publication gate passed');
