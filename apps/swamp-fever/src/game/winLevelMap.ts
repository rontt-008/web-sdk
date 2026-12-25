// the math's win levels (the big ones' screen: BigWin)
export const winLevelMap = {
	1: { level: 1, alias: 'zero', type: 'small' },
	2: { level: 2, alias: 'standard', type: 'small' },
	3: { level: 3, alias: 'small', type: 'small' },
	4: { level: 4, alias: 'nice', type: 'medium' },
	5: { level: 5, alias: 'substantial', type: 'medium' },
	6: { level: 6, alias: 'big', type: 'big' },
	7: { level: 7, alias: 'superwin', type: 'big' },
	8: { level: 8, alias: 'mega', type: 'big' },
	9: { level: 9, alias: 'epic', type: 'big' },
	10: { level: 10, alias: 'max', type: 'big' },
} as const;

export type WinLevelMap = typeof winLevelMap;
export type WinLevel = keyof typeof winLevelMap;
export type WinLevelData = WinLevelMap[WinLevel];
export type WinLevelAlias = WinLevelData['alias'];
