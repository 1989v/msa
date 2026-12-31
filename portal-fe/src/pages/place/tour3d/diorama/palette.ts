import kit from './kit.json';

export const layers = kit as { layers: number; w: number; h: number; tex: Record<string, { layer: number; x: number; w: number; rot: number; wrap: number }> };

/** Shading families of the one surface shader. */
export const KIND: Record<string, number> = {
  tile: 1, tilec: 2, stone: 3, terrace: 3, plaster: 4, plasterd: 4, pinewall: 4, soil: 5, court: 6, slab: 7, brick: 8, rock: 9, leaf: 10, leaf2: 10, bronze: 11, clay: 12, ornament: 12,
  roofpat: 13, h_scroll: 14, h_phoenix: 14, iron: 15, ashlar: 16, brickwall: 17, plank: 18, ridgetile: 19, soffitpat: 20,
  facade_apt: 21, facade_office: 21, facade_glass: 21, facade_shop: 21, facade_brick: 21, facade_house: 21, facade_paint: 21, culm: 24,
  roof_green: 22, roof_grey: 22, roof_tilemod: 22, ground: 23, concrete: 24, metal: 24, steel: 24, white: 24, water: 25, foam: 30, glass: 26, sand: 5, cliff: 27,
  tileb: 1, tilecb: 2, roofpatb: 13, thatch: 28, mud: 5, granite: 16, marble: 3, brickred: 17, copper: 24, goldleaf: 24, tower: 24, navy: 24, orangered: 24, blackmetal: 24, panel: 29, reed: 28, sagoe: 17, pinkwall: 4,
  housepaint: 38, sheetroof: 39, claytile: 40, ocherbrick: 17, blockpaver: 17, lawn: 31, purple: 24, yellow: 24, redroof: 22, birch: 32, bloomr: 33, bloomp: 33, bloomv: 33, bloomy: 33, bloomw: 33, blossom: 33, pane: 26, slabrock: 27, searock: 27, fieldstone: 34, basalt: 27, tuff: 27, limestone: 27, karst: 27, shale: 27, crag: 27, turfcrag: 27, gravel: 5, scoria: 5, blacksand: 5, aggregate: 5, slate: 22, maroon: 18, willow: 10, petal: 33, lotuspad: 33,
  oldbark: 35, frond: 36, fern: 36, duff: 37, sprig: 36, bogwood: 35,
};
/** Family-specific variant: facade type, or a lighter painted surface. */
export const VARIANT: Record<string, number> = { willow: 2, petal: 2, lotuspad: 3, ocherbrick: 1, blockpaver: 2, sprig: 2, bogwood: 1, facade_apt: 0, facade_office: 1, facade_glass: 2, facade_shop: 3, facade_brick: 4, facade_house: 5, facade_paint: 6, raf_end: 1, gold: 1, eaveband: 1, eavebandp: 1, brband: 1, wingband: 1, door_han: 1, metal: 1, leaf2: 1, brickred: 1, goldleaf: 2, granite: 1, blackmetal: 1, navy: 1, thatch: 0, sagoe: 2, blossom: 1, pane: 1, slabrock: 1, searock: 2, basalt: 3, tuff: 5, limestone: 5, karst: 4, shale: 7, crag: 8, turfcrag: 9, fern: 1 };
/** Base colours measured from daylight photographs, sRGB 0-255. */
export const COLOUR: Record<string, [number, number, number]> = {
  armtop: [30, 46, 38], armund: [44, 62, 140], red: [104, 29, 18], reddk: [80, 26, 18], green: [44, 96, 72], greendk: [46, 74, 56], blue: [34, 56, 170], dark: [14, 12, 11], pink: [226, 160, 134], orange: [186, 82, 50],
  edgewhite: [214, 208, 194], cap: [92, 146, 114], frame: [56, 118, 92], soffit: [56, 76, 58], wedge: [186, 172, 140], wood: [108, 40, 30], paper: [190, 184, 166], signbg: [16, 14, 14], bark: [88, 74, 58], grass: [116, 128, 58], disc: [104, 104, 102],
  tile: [96, 96, 95], tilec: [62, 63, 66], stone: [190, 182, 167], terrace: [190, 182, 167], plaster: [222, 217, 205], plasterd: [193, 186, 172], soil: [176, 156, 126], brick: [98, 97, 98], bronze: [62, 64, 56], clay: [84, 80, 70], ornament: [66, 67, 69],
  roofpat: [92, 92, 92], iron: [26, 25, 25], rock: [52, 70, 39], pine: [128, 88, 56], pinewall: [226, 219, 203], ashlar: [186, 177, 160], brickwall: [120, 104, 92], plank: [98, 32, 22], ridgetile: [98, 98, 96], soffitpat: [44, 88, 62],
  facade_apt: [214, 210, 200], facade_office: [168, 170, 170], facade_glass: [92, 112, 124], facade_shop: [186, 180, 170], facade_brick: [130, 86, 70], facade_house: [186, 160, 134], facade_paint: [214, 190, 170], culm: [112, 128, 66], roof_green: [82, 106, 88], roof_grey: [146, 144, 138], roof_tilemod: [112, 84, 70],
  ground: [156, 152, 144], concrete: [178, 175, 168], metal: [150, 154, 158], steel: [120, 124, 128], white: [226, 226, 222], water: [44, 62, 54], glass: [46, 57, 62], sand: [214, 196, 162], cliff: [120, 112, 100], tileb: [82, 116, 124], tilecb: [57, 84, 92], roofpatb: [80, 112, 120], thatch: [150, 130, 96], mud: [186, 160, 124], granite: [206, 202, 194], marble: [226, 222, 212], brickred: [128, 70, 56], copper: [112, 144, 130], goldleaf: [150, 124, 78], tower: [214, 212, 204], navy: [44, 58, 96], orangered: [182, 62, 42], blackmetal: [44, 46, 50], panel: [150, 154, 158], reed: [140, 136, 94], canvas: [220, 216, 206], rail: [96, 96, 94], asphalt: [70, 70, 72], lawn: [96, 116, 56], foam: [232, 238, 238], sagoe: [186, 170, 150], pinkwall: [206, 132, 112],
  purple: [128, 92, 172], yellow: [224, 172, 44], redroof: [186, 92, 58], birch: [224, 220, 210], bloomr: [206, 54, 52], bloomp: [232, 142, 172], bloomv: [150, 104, 196], bloomy: [238, 192, 52], bloomw: [240, 236, 226], blossom: [240, 214, 218], pane: [116, 138, 142], slabrock: [172, 165, 153], searock: [128, 116, 98], fieldstone: [168, 158, 142], basalt: [92, 89, 83], crag: [116, 111, 104], turfcrag: [116, 111, 104], gravel: [158, 153, 143], limestone: [164, 157, 144], karst: [106, 97, 83], shale: [140, 134, 123], tuff: [100, 98, 94], scoria: [104, 78, 66], blacksand: [82, 78, 74],
  housepaint: [214, 206, 190], sheetroof: [62, 128, 196], claytile: [198, 98, 62], ocherbrick: [186, 132, 92], blockpaver: [168, 156, 142], timber: [86, 70, 57], stucco: [226, 208, 170], paint: [186, 200, 206], door: [104, 128, 138], aggregate: [160, 132, 112], slate: [96, 98, 100], maroon: [84, 46, 42], petal: [236, 150, 178], lotuspad: [96, 124, 70],
  oldbark: [150, 142, 126], frond: [62, 78, 46], fern: [68, 92, 42], duff: [84, 66, 50], sprig: [112, 138, 52], bogwood: [112, 100, 84],
};
