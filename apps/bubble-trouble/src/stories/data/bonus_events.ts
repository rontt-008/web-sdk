// Test rounds on the 5 x 4 board, only for trying the game out: it has no math of its own yet (scripts/test-rounds.mjs).
export default {
	"reveal": {
		"index": 6,
		"type": "reveal",
		"board": [
			[
				{
					"name": "L3"
				},
				{
					"name": "S",
					"scatter": true
				},
				{
					"name": "H2"
				},
				{
					"name": "H4"
				},
				{
					"name": "L1"
				},
				{
					"name": "L1"
				}
			],
			[
				{
					"name": "H3"
				},
				{
					"name": "L2"
				},
				{
					"name": "L2"
				},
				{
					"name": "H2"
				},
				{
					"name": "L1"
				},
				{
					"name": "L4"
				}
			],
			[
				{
					"name": "H4"
				},
				{
					"name": "H3"
				},
				{
					"name": "L2"
				},
				{
					"name": "H3"
				},
				{
					"name": "H2"
				},
				{
					"name": "L3"
				}
			],
			[
				{
					"name": "L1"
				},
				{
					"name": "L2"
				},
				{
					"name": "L2"
				},
				{
					"name": "W",
					"multiplier": 2
				},
				{
					"name": "L3"
				},
				{
					"name": "L1"
				}
			],
			[
				{
					"name": "L1"
				},
				{
					"name": "L3"
				},
				{
					"name": "H2"
				},
				{
					"name": "H4"
				},
				{
					"name": "H2"
				},
				{
					"name": "L1"
				}
			]
		],
		"paddingPositions": [
			18,
			265,
			149,
			226,
			48
		],
		"gameType": "freegame",
		"anticipation": [
			0,
			0,
			0,
			0,
			0
		]
	},
	"winInfo": {
		"index": 7,
		"type": "winInfo",
		"totalWin": 3000,
		"wins": [
			{
				"symbol": "H2",
				"kind": 5,
				"win": 3000,
				"positions": [
					{
						"reel": 0,
						"row": 2
					},
					{
						"reel": 1,
						"row": 3
					},
					{
						"reel": 2,
						"row": 4
					},
					{
						"reel": 3,
						"row": 3
					},
					{
						"reel": 4,
						"row": 2
					}
				],
				"meta": {
					"lineIndex": 12,
					"multiplier": 2,
					"winWithoutMult": 1500,
					"globalMult": 1,
					"lineMultiplier": 2
				},
				"wilds": [
					{
						"position": {
							"reel": 3,
							"row": 3
						},
						"multiplier": 4
					}
				]
			}
		]
	},
	"setWin": {
		"index": 8,
		"type": "setWin",
		"amount": 3000,
		"winLevel": 7
	},
	"setTotalWin": {
		"index": 9,
		"type": "setTotalWin",
		"amount": 3500
	},
	"freeSpinTrigger": {
		"index": 2,
		"type": "freeSpinTrigger",
		"totalFs": 8,
		"positions": [
			{
				"reel": 1,
				"row": 3
			},
			{
				"reel": 2,
				"row": 2
			},
			{
				"reel": 3,
				"row": 4
			}
		],
		"bonus": "normal"
	},
	"updateFreeSpin": {
		"index": 3,
		"type": "updateFreeSpin",
		"amount": 0,
		"total": 8
	},
	"freeSpinEnd": {
		"index": 42,
		"type": "freeSpinEnd",
		"amount": 1070,
		"winLevel": 5
	},
	"finalWin": {
		"index": 43,
		"type": "finalWin",
		"amount": 1070
	},
	"wildMove": [
		{
			"index": 5,
			"type": "updateFreeSpin",
			"amount": 0,
			"total": 8
		},
		{
			"index": 6,
			"type": "reveal",
			"board": [
				[
					{
						"name": "L3"
					},
					{
						"name": "S",
						"scatter": true
					},
					{
						"name": "H2"
					},
					{
						"name": "H4"
					},
					{
						"name": "L1"
					},
					{
						"name": "L1"
					}
				],
				[
					{
						"name": "H3"
					},
					{
						"name": "L2"
					},
					{
						"name": "L2"
					},
					{
						"name": "H2"
					},
					{
						"name": "L1"
					},
					{
						"name": "L4"
					}
				],
				[
					{
						"name": "H4"
					},
					{
						"name": "H3"
					},
					{
						"name": "L2"
					},
					{
						"name": "H3"
					},
					{
						"name": "H2"
					},
					{
						"name": "L3"
					}
				],
				[
					{
						"name": "L1"
					},
					{
						"name": "L2"
					},
					{
						"name": "L2"
					},
					{
						"name": "W",
						"multiplier": 2
					},
					{
						"name": "L3"
					},
					{
						"name": "L1"
					}
				],
				[
					{
						"name": "L1"
					},
					{
						"name": "L3"
					},
					{
						"name": "H2"
					},
					{
						"name": "H4"
					},
					{
						"name": "H2"
					},
					{
						"name": "L1"
					}
				]
			],
			"paddingPositions": [
				18,
				265,
				149,
				226,
				48
			],
			"gameType": "freegame",
			"anticipation": [
				0,
				0,
				0,
				0,
				0
			]
		},
		{
			"index": 7,
			"type": "winInfo",
			"totalWin": 3000,
			"wins": [
				{
					"symbol": "H2",
					"kind": 5,
					"win": 3000,
					"positions": [
						{
							"reel": 0,
							"row": 2
						},
						{
							"reel": 1,
							"row": 3
						},
						{
							"reel": 2,
							"row": 4
						},
						{
							"reel": 3,
							"row": 3
						},
						{
							"reel": 4,
							"row": 2
						}
					],
					"meta": {
						"lineIndex": 12,
						"multiplier": 2,
						"winWithoutMult": 1500,
						"globalMult": 1,
						"lineMultiplier": 2
					},
					"wilds": [
						{
							"position": {
								"reel": 3,
								"row": 3
							},
							"multiplier": 4
						}
					]
				}
			]
		},
		{
			"index": 8,
			"type": "setWin",
			"amount": 3000,
			"winLevel": 7
		},
		{
			"index": 9,
			"type": "setTotalWin",
			"amount": 3500
		},
		{
			"index": 10,
			"type": "updateFreeSpin",
			"amount": 1,
			"total": 8
		},
		{
			"index": 11,
			"type": "wildMove",
			"moves": [
				{
					"from": {
						"reel": 3,
						"row": 3
					},
					"to": {
						"reel": 2,
						"row": 2
					}
				}
			]
		},
		{
			"index": 12,
			"type": "reveal",
			"board": [
				[
					{
						"name": "H3"
					},
					{
						"name": "H4"
					},
					{
						"name": "H4"
					},
					{
						"name": "SS",
						"scatter": true
					},
					{
						"name": "H4"
					},
					{
						"name": "H4"
					}
				],
				[
					{
						"name": "H1"
					},
					{
						"name": "L1"
					},
					{
						"name": "L1"
					},
					{
						"name": "H4"
					},
					{
						"name": "H4"
					},
					{
						"name": "H2"
					}
				],
				[
					{
						"name": "H4"
					},
					{
						"name": "L4"
					},
					{
						"name": "H1"
					},
					{
						"name": "L2"
					},
					{
						"name": "L2"
					},
					{
						"name": "H1"
					}
				],
				[
					{
						"name": "L4"
					},
					{
						"name": "H3"
					},
					{
						"name": "H3"
					},
					{
						"name": "H3"
					},
					{
						"name": "L3"
					},
					{
						"name": "L3"
					}
				],
				[
					{
						"name": "H1"
					},
					{
						"name": "L3"
					},
					{
						"name": "L3"
					},
					{
						"name": "L4"
					},
					{
						"name": "L4"
					},
					{
						"name": "L1"
					}
				]
			],
			"paddingPositions": [
				288,
				279,
				206,
				159,
				255
			],
			"gameType": "freegame",
			"anticipation": [
				0,
				0,
				0,
				0,
				0
			]
		},
		{
			"index": 13,
			"type": "winInfo",
			"totalWin": 1600,
			"wins": [
				{
					"symbol": "H4",
					"kind": 3,
					"win": 800,
					"positions": [
						{
							"reel": 0,
							"row": 2
						},
						{
							"reel": 1,
							"row": 3
						},
						{
							"reel": 2,
							"row": 2
						}
					],
					"meta": {
						"lineIndex": 5,
						"multiplier": 4,
						"winWithoutMult": 200,
						"globalMult": 1,
						"lineMultiplier": 4
					}
				},
				{
					"symbol": "H4",
					"kind": 3,
					"win": 800,
					"positions": [
						{
							"reel": 0,
							"row": 4
						},
						{
							"reel": 1,
							"row": 3
						},
						{
							"reel": 2,
							"row": 2
						}
					],
					"meta": {
						"lineIndex": 11,
						"multiplier": 4,
						"winWithoutMult": 200,
						"globalMult": 1,
						"lineMultiplier": 4
					},
					"wilds": [
						{
							"position": {
								"reel": 2,
								"row": 2
							},
							"multiplier": 8
						}
					]
				}
			]
		},
		{
			"index": 14,
			"type": "setWin",
			"amount": 1600,
			"winLevel": 6
		},
		{
			"index": 15,
			"type": "setTotalWin",
			"amount": 5100
		},
		{
			"index": 16,
			"type": "updateFreeSpin",
			"amount": 2,
			"total": 8
		},
		{
			"index": 17,
			"type": "wildMove",
			"moves": [
				{
					"from": {
						"reel": 2,
						"row": 2
					},
					"to": {
						"reel": 3,
						"row": 1
					}
				}
			]
		},
		{
			"index": 18,
			"type": "reveal",
			"board": [
				[
					{
						"name": "L4"
					},
					{
						"name": "L4"
					},
					{
						"name": "L4"
					},
					{
						"name": "L3"
					},
					{
						"name": "H2"
					},
					{
						"name": "L2"
					}
				],
				[
					{
						"name": "L1"
					},
					{
						"name": "L4"
					},
					{
						"name": "L3"
					},
					{
						"name": "L3"
					},
					{
						"name": "L2"
					},
					{
						"name": "L2"
					}
				],
				[
					{
						"name": "H2"
					},
					{
						"name": "L4"
					},
					{
						"name": "L2"
					},
					{
						"name": "L2"
					},
					{
						"name": "L2"
					},
					{
						"name": "L4"
					}
				],
				[
					{
						"name": "H4"
					},
					{
						"name": "L3"
					},
					{
						"name": "L3"
					},
					{
						"name": "H4"
					},
					{
						"name": "L1"
					},
					{
						"name": "H4"
					}
				],
				[
					{
						"name": "H2"
					},
					{
						"name": "L1"
					},
					{
						"name": "H1"
					},
					{
						"name": "L2"
					},
					{
						"name": "H3"
					},
					{
						"name": "L2"
					}
				]
			],
			"paddingPositions": [
				275,
				166,
				228,
				121,
				287
			],
			"gameType": "freegame",
			"anticipation": [
				0,
				0,
				0,
				0,
				0
			]
		},
		{
			"index": 19,
			"type": "winInfo",
			"totalWin": 800,
			"wins": [
				{
					"symbol": "L4",
					"kind": 4,
					"win": 800,
					"positions": [
						{
							"reel": 0,
							"row": 1
						},
						{
							"reel": 1,
							"row": 1
						},
						{
							"reel": 2,
							"row": 1
						},
						{
							"reel": 3,
							"row": 1
						}
					],
					"meta": {
						"lineIndex": 0,
						"multiplier": 8,
						"winWithoutMult": 100,
						"globalMult": 1,
						"lineMultiplier": 8
					},
					"wilds": [
						{
							"position": {
								"reel": 3,
								"row": 1
							},
							"multiplier": 16
						}
					]
				}
			]
		},
		{
			"index": 20,
			"type": "setWin",
			"amount": 800,
			"winLevel": 5
		},
		{
			"index": 21,
			"type": "setTotalWin",
			"amount": 5900
		}
	],
	"wildMerge": [
		{
			"index": 3,
			"type": "updateFreeSpin",
			"amount": 0,
			"total": 12
		},
		{
			"index": 4,
			"type": "reveal",
			"board": [
				[
					{
						"name": "L3"
					},
					{
						"name": "L3"
					},
					{
						"name": "L1"
					},
					{
						"name": "L2"
					},
					{
						"name": "L2"
					},
					{
						"name": "L4"
					}
				],
				[
					{
						"name": "L4"
					},
					{
						"name": "H1"
					},
					{
						"name": "L3"
					},
					{
						"name": "H1"
					},
					{
						"name": "H1"
					},
					{
						"name": "L4"
					}
				],
				[
					{
						"name": "L3"
					},
					{
						"name": "W",
						"multiplier": 2
					},
					{
						"name": "H2"
					},
					{
						"name": "H4"
					},
					{
						"name": "L3"
					},
					{
						"name": "L3"
					}
				],
				[
					{
						"name": "L3"
					},
					{
						"name": "W",
						"multiplier": 2
					},
					{
						"name": "W",
						"multiplier": 2
					},
					{
						"name": "S",
						"scatter": true
					},
					{
						"name": "L1"
					},
					{
						"name": "L3"
					}
				],
				[
					{
						"name": "H3"
					},
					{
						"name": "H3"
					},
					{
						"name": "H4"
					},
					{
						"name": "L4"
					},
					{
						"name": "W",
						"multiplier": 2
					},
					{
						"name": "H2"
					}
				]
			],
			"paddingPositions": [
				90,
				29,
				205,
				19,
				156
			],
			"gameType": "freegame",
			"anticipation": [
				0,
				0,
				0,
				0,
				0
			]
		},
		{
			"index": 5,
			"type": "winInfo",
			"totalWin": 400,
			"wins": [
				{
					"symbol": "L3",
					"kind": 4,
					"win": 400,
					"positions": [
						{
							"reel": 0,
							"row": 1
						},
						{
							"reel": 1,
							"row": 2
						},
						{
							"reel": 2,
							"row": 1
						},
						{
							"reel": 3,
							"row": 2
						}
					],
					"meta": {
						"lineIndex": 4,
						"multiplier": 4,
						"winWithoutMult": 100,
						"globalMult": 1,
						"lineMultiplier": 4
					},
					"wilds": [
						{
							"position": {
								"reel": 2,
								"row": 1
							},
							"multiplier": 4
						},
						{
							"position": {
								"reel": 3,
								"row": 2
							},
							"multiplier": 4
						}
					]
				}
			]
		},
		{
			"index": 6,
			"type": "setWin",
			"amount": 400,
			"winLevel": 4
		},
		{
			"index": 7,
			"type": "setTotalWin",
			"amount": 400
		},
		{
			"index": 8,
			"type": "updateFreeSpin",
			"amount": 1,
			"total": 12
		},
		{
			"index": 9,
			"type": "wildMove",
			"moves": [
				{
					"from": {
						"reel": 2,
						"row": 1
					},
					"to": {
						"reel": 3,
						"row": 2
					}
				},
				{
					"from": {
						"reel": 3,
						"row": 1
					},
					"to": {
						"reel": 4,
						"row": 1
					}
				},
				{
					"from": {
						"reel": 3,
						"row": 2
					},
					"to": {
						"reel": 4,
						"row": 2
					}
				},
				{
					"from": {
						"reel": 4,
						"row": 4
					},
					"to": {
						"reel": 3,
						"row": 1
					}
				}
			]
		},
		{
			"index": 10,
			"type": "reveal",
			"board": [
				[
					{
						"name": "L4"
					},
					{
						"name": "H2"
					},
					{
						"name": "L2"
					},
					{
						"name": "L3"
					},
					{
						"name": "L3"
					},
					{
						"name": "L4"
					}
				],
				[
					{
						"name": "L2"
					},
					{
						"name": "L2"
					},
					{
						"name": "H4"
					},
					{
						"name": "H2"
					},
					{
						"name": "L1"
					},
					{
						"name": "L4"
					}
				],
				[
					{
						"name": "H2"
					},
					{
						"name": "H2"
					},
					{
						"name": "L2"
					},
					{
						"name": "H1"
					},
					{
						"name": "H4"
					},
					{
						"name": "H3"
					}
				],
				[
					{
						"name": "L3"
					},
					{
						"name": "H4"
					},
					{
						"name": "H3"
					},
					{
						"name": "H3"
					},
					{
						"name": "H3"
					},
					{
						"name": "H3"
					}
				],
				[
					{
						"name": "H1"
					},
					{
						"name": "H1"
					},
					{
						"name": "H4"
					},
					{
						"name": "H4"
					},
					{
						"name": "L1"
					},
					{
						"name": "L1"
					}
				]
			],
			"paddingPositions": [
				21,
				43,
				272,
				108,
				248
			],
			"gameType": "freegame",
			"anticipation": [
				0,
				0,
				0,
				0,
				0
			]
		},
		{
			"index": 11,
			"type": "wildMerge",
			"from": [
				{
					"reel": 3,
					"row": 2
				},
				{
					"reel": 4,
					"row": 1
				},
				{
					"reel": 4,
					"row": 2
				},
				{
					"reel": 3,
					"row": 1
				}
			],
			"position": {
				"reel": 3,
				"row": 1
			},
			"size": 2,
			"multiplier": 12
		},
		{
			"index": 12,
			"type": "winInfo",
			"totalWin": 4800,
			"wins": [
				{
					"symbol": "L2",
					"kind": 5,
					"win": 4800,
					"positions": [
						{
							"reel": 0,
							"row": 2
						},
						{
							"reel": 1,
							"row": 1
						},
						{
							"reel": 2,
							"row": 2
						},
						{
							"reel": 3,
							"row": 1
						},
						{
							"reel": 4,
							"row": 2
						}
					],
					"meta": {
						"lineIndex": 7,
						"multiplier": 12,
						"winWithoutMult": 400,
						"globalMult": 1,
						"lineMultiplier": 12
					},
					"wilds": [
						{
							"position": {
								"reel": 3,
								"row": 1
							},
							"multiplier": 24
						}
					]
				}
			]
		},
		{
			"index": 13,
			"type": "setWin",
			"amount": 4800,
			"winLevel": 7
		},
		{
			"index": 14,
			"type": "setTotalWin",
			"amount": 5200
		},
		{
			"index": 15,
			"type": "updateFreeSpin",
			"amount": 2,
			"total": 12
		},
		{
			"index": 16,
			"type": "wildMove",
			"moves": [
				{
					"from": {
						"reel": 3,
						"row": 1
					},
					"to": {
						"reel": 3,
						"row": 3
					}
				}
			]
		},
		{
			"index": 17,
			"type": "reveal",
			"board": [
				[
					{
						"name": "L1"
					},
					{
						"name": "L2"
					},
					{
						"name": "L1"
					},
					{
						"name": "L1"
					},
					{
						"name": "L2"
					},
					{
						"name": "H3"
					}
				],
				[
					{
						"name": "L3"
					},
					{
						"name": "L1"
					},
					{
						"name": "L2"
					},
					{
						"name": "L1"
					},
					{
						"name": "H1"
					},
					{
						"name": "H1"
					}
				],
				[
					{
						"name": "L3"
					},
					{
						"name": "H4"
					},
					{
						"name": "L4"
					},
					{
						"name": "L1"
					},
					{
						"name": "L1"
					},
					{
						"name": "H4"
					}
				],
				[
					{
						"name": "L2"
					},
					{
						"name": "L4"
					},
					{
						"name": "L2"
					},
					{
						"name": "H3"
					},
					{
						"name": "H3"
					},
					{
						"name": "H3"
					}
				],
				[
					{
						"name": "L3"
					},
					{
						"name": "L1"
					},
					{
						"name": "S",
						"scatter": true
					},
					{
						"name": "H3"
					},
					{
						"name": "H4"
					},
					{
						"name": "L3"
					}
				]
			],
			"paddingPositions": [
				60,
				295,
				55,
				76,
				165
			],
			"gameType": "freegame",
			"anticipation": [
				0,
				0,
				0,
				0,
				0
			]
		},
		{
			"index": 18,
			"type": "winInfo",
			"totalWin": 16800,
			"wins": [
				{
					"symbol": "L1",
					"kind": 5,
					"win": 9600,
					"positions": [
						{
							"reel": 0,
							"row": 3
						},
						{
							"reel": 1,
							"row": 3
						},
						{
							"reel": 2,
							"row": 3
						},
						{
							"reel": 3,
							"row": 3
						},
						{
							"reel": 4,
							"row": 3
						}
					],
					"meta": {
						"lineIndex": 2,
						"multiplier": 24,
						"winWithoutMult": 400,
						"globalMult": 1,
						"lineMultiplier": 24
					}
				},
				{
					"symbol": "L1",
					"kind": 4,
					"win": 3600,
					"positions": [
						{
							"reel": 0,
							"row": 2
						},
						{
							"reel": 1,
							"row": 3
						},
						{
							"reel": 2,
							"row": 4
						},
						{
							"reel": 3,
							"row": 3
						}
					],
					"meta": {
						"lineIndex": 12,
						"multiplier": 24,
						"winWithoutMult": 150,
						"globalMult": 1,
						"lineMultiplier": 24
					}
				},
				{
					"symbol": "L1",
					"kind": 4,
					"win": 3600,
					"positions": [
						{
							"reel": 0,
							"row": 2
						},
						{
							"reel": 1,
							"row": 3
						},
						{
							"reel": 2,
							"row": 3
						},
						{
							"reel": 3,
							"row": 3
						}
					],
					"meta": {
						"lineIndex": 14,
						"multiplier": 24,
						"winWithoutMult": 150,
						"globalMult": 1,
						"lineMultiplier": 24
					},
					"wilds": [
						{
							"position": {
								"reel": 3,
								"row": 3
							},
							"multiplier": 48
						}
					]
				}
			]
		},
		{
			"index": 19,
			"type": "setWin",
			"amount": 16800,
			"winLevel": 9
		},
		{
			"index": 20,
			"type": "setTotalWin",
			"amount": 22000
		}
	],
	"wildMergeInside": [
		{
			"index": 3,
			"type": "updateFreeSpin",
			"amount": 0,
			"total": 12
		},
		{
			"index": 4,
			"type": "reveal",
			"board": [
				[
					{
						"name": "L4"
					},
					{
						"name": "W",
						"multiplier": 2
					},
					{
						"name": "L3"
					},
					{
						"name": "L4"
					},
					{
						"name": "W",
						"multiplier": 2
					},
					{
						"name": "H4"
					}
				],
				[
					{
						"name": "H2"
					},
					{
						"name": "H2"
					},
					{
						"name": "H2"
					},
					{
						"name": "S",
						"scatter": true
					},
					{
						"name": "H3"
					},
					{
						"name": "L1"
					}
				],
				[
					{
						"name": "H4"
					},
					{
						"name": "H1"
					},
					{
						"name": "W",
						"multiplier": 2
					},
					{
						"name": "L4"
					},
					{
						"name": "W",
						"multiplier": 2
					},
					{
						"name": "L1"
					}
				],
				[
					{
						"name": "L4"
					},
					{
						"name": "W",
						"multiplier": 2
					},
					{
						"name": "W",
						"multiplier": 2
					},
					{
						"name": "L4"
					},
					{
						"name": "S",
						"scatter": true
					},
					{
						"name": "H4"
					}
				],
				[
					{
						"name": "L3"
					},
					{
						"name": "W",
						"multiplier": 2
					},
					{
						"name": "W",
						"multiplier": 2
					},
					{
						"name": "L2"
					},
					{
						"name": "W",
						"multiplier": 2
					},
					{
						"name": "H3"
					}
				]
			],
			"paddingPositions": [
				253,
				204,
				212,
				62,
				249
			],
			"gameType": "freegame",
			"anticipation": [
				0,
				0,
				0,
				0,
				1
			]
		},
		{
			"index": 5,
			"type": "wildMerge",
			"from": [
				{
					"reel": 3,
					"row": 1
				},
				{
					"reel": 3,
					"row": 2
				},
				{
					"reel": 4,
					"row": 1
				},
				{
					"reel": 4,
					"row": 2
				}
			],
			"position": {
				"reel": 3,
				"row": 1
			},
			"size": 2,
			"multiplier": 8
		},
		{
			"index": 6,
			"type": "winInfo",
			"totalWin": 1200,
			"wins": [
				{
					"symbol": "H3",
					"kind": 3,
					"win": 1200,
					"positions": [
						{
							"reel": 0,
							"row": 4
						},
						{
							"reel": 1,
							"row": 4
						},
						{
							"reel": 2,
							"row": 4
						}
					],
					"meta": {
						"lineIndex": 3,
						"multiplier": 4,
						"winWithoutMult": 300,
						"globalMult": 1,
						"lineMultiplier": 4
					},
					"wilds": [
						{
							"position": {
								"reel": 0,
								"row": 4
							},
							"multiplier": 4
						},
						{
							"position": {
								"reel": 2,
								"row": 4
							},
							"multiplier": 4
						}
					]
				}
			]
		},
		{
			"index": 7,
			"type": "setWin",
			"amount": 1200,
			"winLevel": 5
		},
		{
			"index": 8,
			"type": "setTotalWin",
			"amount": 1200
		},
		{
			"index": 9,
			"type": "updateFreeSpin",
			"amount": 1,
			"total": 12
		},
		{
			"index": 10,
			"type": "wildMove",
			"moves": [
				{
					"from": {
						"reel": 0,
						"row": 1
					},
					"to": {
						"reel": 2,
						"row": 3
					}
				},
				{
					"from": {
						"reel": 0,
						"row": 4
					},
					"to": {
						"reel": 2,
						"row": 4
					}
				},
				{
					"from": {
						"reel": 2,
						"row": 2
					},
					"to": {
						"reel": 4,
						"row": 4
					}
				},
				{
					"from": {
						"reel": 2,
						"row": 4
					},
					"to": {
						"reel": 2,
						"row": 2
					}
				},
				{
					"from": {
						"reel": 4,
						"row": 4
					},
					"to": {
						"reel": 3,
						"row": 4
					}
				},
				{
					"from": {
						"reel": 3,
						"row": 1
					},
					"to": {
						"reel": 3,
						"row": 2
					}
				}
			]
		},
		{
			"index": 11,
			"type": "reveal",
			"board": [
				[
					{
						"name": "H3"
					},
					{
						"name": "L1"
					},
					{
						"name": "L1"
					},
					{
						"name": "H3"
					},
					{
						"name": "L2"
					},
					{
						"name": "L3"
					}
				],
				[
					{
						"name": "L4"
					},
					{
						"name": "L2"
					},
					{
						"name": "L1"
					},
					{
						"name": "L1"
					},
					{
						"name": "L4"
					},
					{
						"name": "H3"
					}
				],
				[
					{
						"name": "H2"
					},
					{
						"name": "H2"
					},
					{
						"name": "H4"
					},
					{
						"name": "H2"
					},
					{
						"name": "L4"
					},
					{
						"name": "L2"
					}
				],
				[
					{
						"name": "H4"
					},
					{
						"name": "H4"
					},
					{
						"name": "H3"
					},
					{
						"name": "L1"
					},
					{
						"name": "L1"
					},
					{
						"name": "L1"
					}
				],
				[
					{
						"name": "H4"
					},
					{
						"name": "L3"
					},
					{
						"name": "L3"
					},
					{
						"name": "L3"
					},
					{
						"name": "L4"
					},
					{
						"name": "L4"
					}
				]
			],
			"paddingPositions": [
				225,
				130,
				136,
				42,
				228
			],
			"gameType": "freegame",
			"anticipation": [
				0,
				0,
				0,
				0,
				0
			]
		},
		{
			"index": 12,
			"type": "wildMerge",
			"from": [
				{
					"reel": 2,
					"row": 3
				},
				{
					"reel": 2,
					"row": 4
				},
				{
					"reel": 4,
					"row": 4
				},
				{
					"reel": 2,
					"row": 2
				},
				{
					"reel": 3,
					"row": 4
				},
				{
					"reel": 3,
					"row": 2
				}
			],
			"position": {
				"reel": 2,
				"row": 2
			},
			"size": 3,
			"multiplier": 22
		},
		{
			"index": 13,
			"type": "winInfo",
			"totalWin": 44000,
			"wins": [
				{
					"symbol": "L1",
					"kind": 5,
					"win": 8800,
					"positions": [
						{
							"reel": 0,
							"row": 2
						},
						{
							"reel": 1,
							"row": 2
						},
						{
							"reel": 2,
							"row": 2
						},
						{
							"reel": 3,
							"row": 2
						},
						{
							"reel": 4,
							"row": 2
						}
					],
					"meta": {
						"lineIndex": 1,
						"multiplier": 22,
						"winWithoutMult": 400,
						"globalMult": 1,
						"lineMultiplier": 22
					}
				},
				{
					"symbol": "L1",
					"kind": 5,
					"win": 8800,
					"positions": [
						{
							"reel": 0,
							"row": 2
						},
						{
							"reel": 1,
							"row": 3
						},
						{
							"reel": 2,
							"row": 2
						},
						{
							"reel": 3,
							"row": 3
						},
						{
							"reel": 4,
							"row": 2
						}
					],
					"meta": {
						"lineIndex": 5,
						"multiplier": 22,
						"winWithoutMult": 400,
						"globalMult": 1,
						"lineMultiplier": 22
					}
				},
				{
					"symbol": "L1",
					"kind": 5,
					"win": 8800,
					"positions": [
						{
							"reel": 0,
							"row": 1
						},
						{
							"reel": 1,
							"row": 2
						},
						{
							"reel": 2,
							"row": 3
						},
						{
							"reel": 3,
							"row": 4
						},
						{
							"reel": 4,
							"row": 4
						}
					],
					"meta": {
						"lineIndex": 10,
						"multiplier": 22,
						"winWithoutMult": 400,
						"globalMult": 1,
						"lineMultiplier": 22
					}
				},
				{
					"symbol": "L1",
					"kind": 5,
					"win": 8800,
					"positions": [
						{
							"reel": 0,
							"row": 2
						},
						{
							"reel": 1,
							"row": 3
						},
						{
							"reel": 2,
							"row": 4
						},
						{
							"reel": 3,
							"row": 3
						},
						{
							"reel": 4,
							"row": 2
						}
					],
					"meta": {
						"lineIndex": 12,
						"multiplier": 22,
						"winWithoutMult": 400,
						"globalMult": 1,
						"lineMultiplier": 22
					}
				},
				{
					"symbol": "L1",
					"kind": 5,
					"win": 8800,
					"positions": [
						{
							"reel": 0,
							"row": 2
						},
						{
							"reel": 1,
							"row": 3
						},
						{
							"reel": 2,
							"row": 3
						},
						{
							"reel": 3,
							"row": 3
						},
						{
							"reel": 4,
							"row": 2
						}
					],
					"meta": {
						"lineIndex": 14,
						"multiplier": 22,
						"winWithoutMult": 400,
						"globalMult": 1,
						"lineMultiplier": 22
					},
					"wilds": [
						{
							"position": {
								"reel": 2,
								"row": 2
							},
							"multiplier": 44
						}
					]
				}
			]
		},
		{
			"index": 14,
			"type": "setWin",
			"amount": 44000,
			"winLevel": 9
		},
		{
			"index": 15,
			"type": "setTotalWin",
			"amount": 45200
		}
	],
	"retrigger": [
		{
			"index": 12,
			"type": "reveal",
			"board": [
				[
					{
						"name": "H3"
					},
					{
						"name": "H3"
					},
					{
						"name": "L3"
					},
					{
						"name": "H3"
					},
					{
						"name": "L3"
					},
					{
						"name": "L3"
					}
				],
				[
					{
						"name": "L3"
					},
					{
						"name": "H2"
					},
					{
						"name": "S",
						"scatter": true
					},
					{
						"name": "H4"
					},
					{
						"name": "L4"
					},
					{
						"name": "H1"
					}
				],
				[
					{
						"name": "L3"
					},
					{
						"name": "L1"
					},
					{
						"name": "S",
						"scatter": true
					},
					{
						"name": "H3"
					},
					{
						"name": "L3"
					},
					{
						"name": "H2"
					}
				],
				[
					{
						"name": "H4"
					},
					{
						"name": "SS",
						"scatter": true
					},
					{
						"name": "L3"
					},
					{
						"name": "H4"
					},
					{
						"name": "H4"
					},
					{
						"name": "H4"
					}
				],
				[
					{
						"name": "L3"
					},
					{
						"name": "L3"
					},
					{
						"name": "L1"
					},
					{
						"name": "H1"
					},
					{
						"name": "S",
						"scatter": true
					},
					{
						"name": "H4"
					}
				]
			],
			"paddingPositions": [
				221,
				29,
				53,
				233,
				112
			],
			"gameType": "freegame",
			"anticipation": [
				0,
				0,
				0,
				1,
				2
			]
		},
		{
			"index": 13,
			"type": "setTotalWin",
			"amount": 1300
		},
		{
			"index": 14,
			"type": "freeSpinRetrigger",
			"totalFs": 13,
			"positions": [
				{
					"reel": 1,
					"row": 2
				},
				{
					"reel": 2,
					"row": 2
				},
				{
					"reel": 3,
					"row": 1
				},
				{
					"reel": 4,
					"row": 4
				}
			]
		}
	]
};
