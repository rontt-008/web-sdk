// Test rounds on the 5 x 4 board, only for trying the game out: it has no math of its own yet (scripts/test-rounds.mjs).
export default {
	"reveal": {
		"index": 0,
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
					"name": "H2"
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
					"name": "L4"
				},
				{
					"name": "L1"
				},
				{
					"name": "L2"
				},
				{
					"name": "S",
					"scatter": true
				},
				{
					"name": "H2"
				},
				{
					"name": "L1"
				}
			],
			[
				{
					"name": "L3"
				},
				{
					"name": "S",
					"scatter": true
				},
				{
					"name": "H1"
				},
				{
					"name": "H2"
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
					"name": "L4"
				},
				{
					"name": "H4"
				},
				{
					"name": "L1"
				},
				{
					"name": "L4"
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
					"name": "L2"
				},
				{
					"name": "H4"
				},
				{
					"name": "L4"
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
			73,
			181,
			75,
			179,
			114
		],
		"gameType": "basegame",
		"anticipation": [
			0,
			0,
			0,
			1,
			2
		]
	},
	"winInfo": {
		"index": 1,
		"type": "winInfo",
		"totalWin": 60,
		"wins": [
			{
				"symbol": "L4",
				"kind": 3,
				"win": 60,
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
					}
				],
				"meta": {
					"lineIndex": 14,
					"multiplier": 2,
					"winWithoutMult": 30,
					"globalMult": 1,
					"lineMultiplier": 2
				},
				"wilds": [
					{
						"position": {
							"reel": 2,
							"row": 3
						},
						"multiplier": 4
					}
				]
			}
		]
	},
	"setWin": {
		"index": 2,
		"type": "setWin",
		"amount": 60,
		"winLevel": 2
	},
	"setTotalWin": {
		"index": 3,
		"type": "setTotalWin",
		"amount": 60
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
	"symbolPop": [
		{
			"index": 0,
			"type": "reveal",
			"board": [
				[
					{
						"name": "L1"
					},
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
						"name": "H1"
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
						"name": "L1"
					},
					{
						"name": "L1"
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
						"name": "H2"
					},
					{
						"name": "H2"
					},
					{
						"name": "H3"
					},
					{
						"name": "L2"
					}
				],
				[
					{
						"name": "L4"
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
						"name": "H2"
					},
					{
						"name": "L3"
					},
					{
						"name": "S",
						"scatter": true
					},
					{
						"name": "L3"
					},
					{
						"name": "L2"
					}
				]
			],
			"paddingPositions": [
				155,
				283,
				33,
				226,
				213
			],
			"gameType": "basegame",
			"anticipation": [
				0,
				0,
				0,
				0,
				0
			]
		},
		{
			"index": 1,
			"type": "symbolPop",
			"position": {
				"reel": 0,
				"row": 4
			},
			"symbol": "S"
		},
		{
			"index": 2,
			"type": "setTotalWin",
			"amount": 0
		},
		{
			"index": 3,
			"type": "freeSpinTrigger",
			"totalFs": 8,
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
					"reel": 4,
					"row": 3
				}
			],
			"bonus": "normal"
		}
	],
	"symbolPopSuper": [
		{
			"index": 0,
			"type": "reveal",
			"board": [
				[
					{
						"name": "H1"
					},
					{
						"name": "H1"
					},
					{
						"name": "S",
						"scatter": true
					},
					{
						"name": "L4"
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
						"name": "H2"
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
						"name": "L2"
					},
					{
						"name": "L2"
					},
					{
						"name": "H2"
					}
				],
				[
					{
						"name": "L2"
					},
					{
						"name": "H4"
					},
					{
						"name": "L3"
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
						"name": "L1"
					},
					{
						"name": "H4"
					},
					{
						"name": "S",
						"scatter": true
					},
					{
						"name": "H4"
					},
					{
						"name": "H4"
					},
					{
						"name": "H3"
					}
				]
			],
			"paddingPositions": [
				178,
				33,
				8,
				112,
				160
			],
			"gameType": "basegame",
			"anticipation": [
				0,
				0,
				0,
				0,
				0
			]
		},
		{
			"index": 1,
			"type": "symbolPop",
			"position": {
				"reel": 2,
				"row": 4
			},
			"symbol": "SS"
		},
		{
			"index": 2,
			"type": "setTotalWin",
			"amount": 0
		},
		{
			"index": 3,
			"type": "freeSpinTrigger",
			"totalFs": 10,
			"positions": [
				{
					"reel": 0,
					"row": 2
				},
				{
					"reel": 2,
					"row": 4
				},
				{
					"reel": 4,
					"row": 2
				}
			],
			"bonus": "super"
		}
	],
	"symbolPopEpic": [
		{
			"index": 0,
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
						"name": "H3"
					},
					{
						"name": "L4"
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
						"name": "L4"
					},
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
						"name": "L3"
					},
					{
						"name": "L1"
					}
				],
				[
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
						"name": "H4"
					},
					{
						"name": "SS",
						"scatter": true
					},
					{
						"name": "H2"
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
						"name": "L2"
					},
					{
						"name": "L4"
					},
					{
						"name": "L2"
					},
					{
						"name": "L4"
					},
					{
						"name": "S",
						"scatter": true
					},
					{
						"name": "L4"
					}
				]
			],
			"paddingPositions": [
				238,
				189,
				234,
				276,
				278
			],
			"gameType": "basegame",
			"anticipation": [
				0,
				0,
				0,
				0,
				0
			]
		},
		{
			"index": 1,
			"type": "symbolPop",
			"position": {
				"reel": 0,
				"row": 3
			},
			"symbol": "SS"
		},
		{
			"index": 2,
			"type": "setTotalWin",
			"amount": 0
		},
		{
			"index": 3,
			"type": "freeSpinTrigger",
			"totalFs": 12,
			"positions": [
				{
					"reel": 0,
					"row": 3
				},
				{
					"reel": 3,
					"row": 2
				},
				{
					"reel": 4,
					"row": 4
				}
			],
			"bonus": "epic"
		}
	],
	"normalTrigger": [
		{
			"index": 0,
			"type": "reveal",
			"board": [
				[
					{
						"name": "H4"
					},
					{
						"name": "S",
						"scatter": true
					},
					{
						"name": "H2"
					},
					{
						"name": "L2"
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
						"name": "H2"
					},
					{
						"name": "L3"
					},
					{
						"name": "S",
						"scatter": true
					},
					{
						"name": "L3"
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
						"name": "L4"
					},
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
					}
				],
				[
					{
						"name": "H3"
					},
					{
						"name": "S",
						"scatter": true
					},
					{
						"name": "H1"
					},
					{
						"name": "H3"
					},
					{
						"name": "H4"
					},
					{
						"name": "H4"
					}
				]
			],
			"paddingPositions": [
				47,
				45,
				79,
				144,
				108
			],
			"gameType": "basegame",
			"anticipation": [
				0,
				0,
				1,
				2,
				3
			]
		},
		{
			"index": 1,
			"type": "setTotalWin",
			"amount": 0
		},
		{
			"index": 2,
			"type": "freeSpinTrigger",
			"totalFs": 8,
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
					"reel": 4,
					"row": 1
				}
			],
			"bonus": "normal"
		}
	],
	"superTrigger": [
		{
			"index": 0,
			"type": "reveal",
			"board": [
				[
					{
						"name": "H4"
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
						"name": "SS",
						"scatter": true
					},
					{
						"name": "H2"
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
						"name": "L4"
					},
					{
						"name": "H1"
					},
					{
						"name": "L1"
					},
					{
						"name": "H2"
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
						"name": "H1"
					},
					{
						"name": "L3"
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
						"name": "L2"
					},
					{
						"name": "L2"
					},
					{
						"name": "L1"
					},
					{
						"name": "L4"
					},
					{
						"name": "L4"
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
						"name": "L3"
					},
					{
						"name": "L3"
					},
					{
						"name": "L3"
					},
					{
						"name": "S",
						"scatter": true
					},
					{
						"name": "L2"
					}
				]
			],
			"paddingPositions": [
				60,
				59,
				245,
				236,
				212
			],
			"gameType": "basegame",
			"anticipation": [
				0,
				0,
				0,
				1,
				2
			]
		},
		{
			"index": 1,
			"type": "setTotalWin",
			"amount": 0
		},
		{
			"index": 2,
			"type": "freeSpinTrigger",
			"totalFs": 10,
			"positions": [
				{
					"reel": 0,
					"row": 4
				},
				{
					"reel": 2,
					"row": 4
				},
				{
					"reel": 4,
					"row": 4
				}
			],
			"bonus": "super"
		}
	],
	"epicTrigger": [
		{
			"index": 0,
			"type": "reveal",
			"board": [
				[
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
					},
					{
						"name": "L1"
					}
				],
				[
					{
						"name": "L2"
					},
					{
						"name": "H4"
					},
					{
						"name": "H4"
					},
					{
						"name": "H4"
					},
					{
						"name": "H4"
					},
					{
						"name": "L1"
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
						"name": "H3"
					},
					{
						"name": "SS",
						"scatter": true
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
						"name": "L1"
					},
					{
						"name": "SS",
						"scatter": true
					},
					{
						"name": "H4"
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
						"name": "L2"
					},
					{
						"name": "L1"
					},
					{
						"name": "S",
						"scatter": true
					},
					{
						"name": "L2"
					},
					{
						"name": "L3"
					},
					{
						"name": "L3"
					}
				]
			],
			"paddingPositions": [
				175,
				180,
				283,
				226,
				239
			],
			"gameType": "basegame",
			"anticipation": [
				0,
				0,
				0,
				0,
				1
			]
		},
		{
			"index": 1,
			"type": "setTotalWin",
			"amount": 0
		},
		{
			"index": 2,
			"type": "freeSpinTrigger",
			"totalFs": 12,
			"positions": [
				{
					"reel": 2,
					"row": 3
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
			"bonus": "epic"
		}
	],
	"mythicalTrigger": [
		{
			"index": 0,
			"type": "reveal",
			"board": [
				[
					{
						"name": "L3"
					},
					{
						"name": "L4"
					},
					{
						"name": "L1"
					},
					{
						"name": "SS",
						"scatter": true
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
						"name": "H1"
					},
					{
						"name": "H1"
					},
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
					}
				],
				[
					{
						"name": "H2"
					},
					{
						"name": "SS",
						"scatter": true
					},
					{
						"name": "H4"
					},
					{
						"name": "L2"
					},
					{
						"name": "H3"
					},
					{
						"name": "L4"
					}
				],
				[
					{
						"name": "H3"
					},
					{
						"name": "H4"
					},
					{
						"name": "H3"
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
				],
				[
					{
						"name": "L1"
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
						"name": "SS",
						"scatter": true
					},
					{
						"name": "H2"
					}
				]
			],
			"paddingPositions": [
				28,
				251,
				6,
				3,
				158
			],
			"gameType": "basegame",
			"anticipation": [
				0,
				0,
				0,
				1,
				2
			]
		},
		{
			"index": 1,
			"type": "setTotalWin",
			"amount": 0
		},
		{
			"index": 2,
			"type": "freeSpinTrigger",
			"totalFs": 12,
			"positions": [
				{
					"reel": 0,
					"row": 3
				},
				{
					"reel": 2,
					"row": 1
				},
				{
					"reel": 4,
					"row": 4
				}
			],
			"bonus": "mythical"
		}
	],
	"wildHit": [
		{
			"index": 0,
			"type": "reveal",
			"board": [
				[
					{
						"name": "L1"
					},
					{
						"name": "L4"
					},
					{
						"name": "L4"
					},
					{
						"name": "L1"
					},
					{
						"name": "H2"
					},
					{
						"name": "H1"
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
						"name": "L4"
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
						"name": "H3"
					},
					{
						"name": "H3"
					},
					{
						"name": "H3"
					},
					{
						"name": "W",
						"multiplier": 2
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
						"name": "H2"
					},
					{
						"name": "L4"
					},
					{
						"name": "L2"
					},
					{
						"name": "H4"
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
						"name": "L3"
					},
					{
						"name": "L2"
					},
					{
						"name": "L4"
					},
					{
						"name": "H2"
					},
					{
						"name": "H2"
					}
				]
			],
			"paddingPositions": [
				227,
				115,
				254,
				299,
				144
			],
			"gameType": "basegame",
			"anticipation": [
				0,
				0,
				0,
				0,
				0
			]
		},
		{
			"index": 1,
			"type": "winInfo",
			"totalWin": 60,
			"wins": [
				{
					"symbol": "L4",
					"kind": 3,
					"win": 60,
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
						}
					],
					"meta": {
						"lineIndex": 14,
						"multiplier": 2,
						"winWithoutMult": 30,
						"globalMult": 1,
						"lineMultiplier": 2
					},
					"wilds": [
						{
							"position": {
								"reel": 2,
								"row": 3
							},
							"multiplier": 4
						}
					]
				}
			]
		},
		{
			"index": 2,
			"type": "setWin",
			"amount": 60,
			"winLevel": 2
		},
		{
			"index": 3,
			"type": "setTotalWin",
			"amount": 60
		},
		{
			"index": 4,
			"type": "finalWin",
			"amount": 60
		}
	],
	"wildMerge": [
		{
			"index": 0,
			"type": "reveal",
			"board": [
				[
					{
						"name": "L1"
					},
					{
						"name": "H2"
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
						"name": "L3"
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
						"name": "L1"
					},
					{
						"name": "H3"
					},
					{
						"name": "H3"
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
						"name": "H3"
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
						"name": "L1"
					}
				],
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
						"name": "W",
						"multiplier": 2
					},
					{
						"name": "W",
						"multiplier": 2
					},
					{
						"name": "H3"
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
						"name": "H2"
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
						"name": "H1"
					}
				]
			],
			"paddingPositions": [
				121,
				129,
				116,
				221,
				40
			],
			"gameType": "basegame",
			"anticipation": [
				0,
				0,
				0,
				0,
				0
			]
		},
		{
			"index": 1,
			"type": "wildMerge",
			"from": [
				{
					"reel": 3,
					"row": 3
				},
				{
					"reel": 3,
					"row": 4
				},
				{
					"reel": 4,
					"row": 3
				},
				{
					"reel": 4,
					"row": 4
				}
			],
			"position": {
				"reel": 3,
				"row": 3
			},
			"size": 2,
			"multiplier": 8
		},
		{
			"index": 2,
			"type": "winInfo",
			"totalWin": 40,
			"wins": [
				{
					"symbol": "L1",
					"kind": 3,
					"win": 40,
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
						}
					],
					"meta": {
						"lineIndex": 1,
						"multiplier": 1,
						"winWithoutMult": 40,
						"globalMult": 1,
						"lineMultiplier": 1
					}
				}
			]
		},
		{
			"index": 3,
			"type": "setWin",
			"amount": 40,
			"winLevel": 2
		},
		{
			"index": 4,
			"type": "setTotalWin",
			"amount": 40
		},
		{
			"index": 5,
			"type": "finalWin",
			"amount": 40
		}
	],
	"wildMergeBig": [
		{
			"index": 0,
			"type": "reveal",
			"board": [
				[
					{
						"name": "H4"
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
						"name": "H4"
					},
					{
						"name": "L1"
					}
				],
				[
					{
						"name": "H1"
					},
					{
						"name": "H4"
					},
					{
						"name": "L2"
					},
					{
						"name": "H2"
					},
					{
						"name": "H2"
					},
					{
						"name": "H2"
					}
				],
				[
					{
						"name": "L2"
					},
					{
						"name": "H2"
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
						"name": "W",
						"multiplier": 2
					},
					{
						"name": "L1"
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
						"name": "W",
						"multiplier": 2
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
						"name": "W",
						"multiplier": 2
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
						"name": "H2"
					}
				]
			],
			"paddingPositions": [
				56,
				49,
				188,
				240,
				271
			],
			"gameType": "basegame",
			"anticipation": [
				0,
				0,
				0,
				0,
				0
			]
		},
		{
			"index": 1,
			"type": "wildMerge",
			"from": [
				{
					"reel": 2,
					"row": 2
				},
				{
					"reel": 2,
					"row": 3
				},
				{
					"reel": 2,
					"row": 4
				},
				{
					"reel": 3,
					"row": 2
				},
				{
					"reel": 3,
					"row": 3
				},
				{
					"reel": 3,
					"row": 4
				},
				{
					"reel": 4,
					"row": 2
				},
				{
					"reel": 4,
					"row": 3
				},
				{
					"reel": 4,
					"row": 4
				}
			],
			"position": {
				"reel": 2,
				"row": 2
			},
			"size": 3,
			"multiplier": 18
		},
		{
			"index": 2,
			"type": "winInfo",
			"totalWin": 64800,
			"wins": [
				{
					"symbol": "H2",
					"kind": 5,
					"win": 27000,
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
						"multiplier": 18,
						"winWithoutMult": 1500,
						"globalMult": 1,
						"lineMultiplier": 18
					}
				},
				{
					"symbol": "H2",
					"kind": 5,
					"win": 27000,
					"positions": [
						{
							"reel": 0,
							"row": 3
						},
						{
							"reel": 1,
							"row": 4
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
							"row": 3
						}
					],
					"meta": {
						"lineIndex": 6,
						"multiplier": 18,
						"winWithoutMult": 1500,
						"globalMult": 1,
						"lineMultiplier": 18
					}
				},
				{
					"symbol": "H4",
					"kind": 3,
					"win": 3600,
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
						}
					],
					"meta": {
						"lineIndex": 7,
						"multiplier": 18,
						"winWithoutMult": 200,
						"globalMult": 1,
						"lineMultiplier": 18
					}
				},
				{
					"symbol": "L2",
					"kind": 5,
					"win": 7200,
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
						"multiplier": 18,
						"winWithoutMult": 400,
						"globalMult": 1,
						"lineMultiplier": 18
					},
					"wilds": [
						{
							"position": {
								"reel": 2,
								"row": 2
							},
							"multiplier": 36
						}
					]
				}
			]
		},
		{
			"index": 3,
			"type": "setWin",
			"amount": 64800,
			"winLevel": 9
		},
		{
			"index": 4,
			"type": "setTotalWin",
			"amount": 64800
		},
		{
			"index": 5,
			"type": "finalWin",
			"amount": 64800
		}
	],
	"featureSpin": [
		{
			"index": 0,
			"type": "reveal",
			"board": [
				[
					{
						"name": "H4"
					},
					{
						"name": "L2"
					},
					{
						"name": "H4"
					},
					{
						"name": "W",
						"multiplier": 2
					},
					{
						"name": "H4"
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
						"name": "L3"
					},
					{
						"name": "H2"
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
						"name": "H3"
					},
					{
						"name": "H3"
					},
					{
						"name": "L1"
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
						"name": "H1"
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
						"name": "L3"
					},
					{
						"name": "L2"
					}
				]
			],
			"paddingPositions": [
				47,
				2,
				164,
				178,
				81
			],
			"gameType": "basegame",
			"anticipation": [
				0,
				0,
				0,
				0,
				0
			]
		},
		{
			"index": 1,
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
			"index": 2,
			"type": "winInfo",
			"totalWin": 18000,
			"wins": [
				{
					"symbol": "H3",
					"kind": 4,
					"win": 6000,
					"positions": [
						{
							"reel": 0,
							"row": 3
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
							"row": 2
						}
					],
					"meta": {
						"lineIndex": 8,
						"multiplier": 12,
						"winWithoutMult": 500,
						"globalMult": 1,
						"lineMultiplier": 12
					}
				},
				{
					"symbol": "H2",
					"kind": 4,
					"win": 12000,
					"positions": [
						{
							"reel": 0,
							"row": 3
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
						"lineIndex": 13,
						"multiplier": 12,
						"winWithoutMult": 1000,
						"globalMult": 1,
						"lineMultiplier": 12
					},
					"wilds": [
						{
							"position": {
								"reel": 0,
								"row": 3
							},
							"multiplier": 4
						},
						{
							"position": {
								"reel": 1,
								"row": 2
							},
							"multiplier": 4
						},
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
			"index": 3,
			"type": "setWin",
			"amount": 18000,
			"winLevel": 9
		},
		{
			"index": 4,
			"type": "setTotalWin",
			"amount": 18000
		},
		{
			"index": 5,
			"type": "finalWin",
			"amount": 18000
		}
	]
};
