// The game's settings on the 5 x 4 board. It has no math of its own yet (the user, 2026-12-25: "NO MATH YET"): the pays, modes and
// prices are Swamp Fever's, and the 15 lines are stand-ins till the real math comes.
export default {
	"providerName": "sample_provider",
	"gameName": "bubble_trouble",
	"gameID": "bubble_trouble",
	"rtp": 0.9665,
	"numReels": 5,
	"numRows": [
		4,
		4,
		4,
		4,
		4
	],
	"betModes": {
		"base": {
			"cost": 1.0,
			"feature": true,
			"buyBonus": false,
			"rtp": 0.9665,
			"max_win": 25000.0,
			"volatility": 29.31
		},
		"boost": {
			"cost": 2.0,
			"feature": true,
			"buyBonus": false,
			"rtp": 0.9665,
			"max_win": 25000.0,
			"volatility": 23.52
		},
		"super_boost": {
			"cost": 10.0,
			"feature": true,
			"buyBonus": false,
			"rtp": 0.9665,
			"max_win": 25000.0,
			"volatility": 15.72
		},
		"feature_spin": {
			"cost": 100.0,
			"feature": true,
			"buyBonus": false,
			"rtp": 0.9665,
			"max_win": 25000.0,
			"volatility": 2.73
		},
		"bonus": {
			"cost": 100.0,
			"feature": false,
			"buyBonus": true,
			"rtp": 0.9665,
			"max_win": 25000.0,
			"volatility": 2.07
		},
		"super_bonus": {
			"cost": 300.0,
			"feature": false,
			"buyBonus": true,
			"rtp": 0.9665,
			"max_win": 25000.0,
			"volatility": 2.07
		},
		"mystery_bonus": {
			"cost": 500.0,
			"feature": false,
			"buyBonus": true,
			"rtp": 0.9665,
			"max_win": 25000.0,
			"volatility": 3.75
		}
	},
	"paylines": {
		"1": [
			0,
			0,
			0,
			0,
			0
		],
		"2": [
			1,
			1,
			1,
			1,
			1
		],
		"3": [
			2,
			2,
			2,
			2,
			2
		],
		"4": [
			3,
			3,
			3,
			3,
			3
		],
		"5": [
			0,
			1,
			0,
			1,
			0
		],
		"6": [
			1,
			2,
			1,
			2,
			1
		],
		"7": [
			2,
			3,
			2,
			3,
			2
		],
		"8": [
			1,
			0,
			1,
			0,
			1
		],
		"9": [
			2,
			1,
			2,
			1,
			2
		],
		"10": [
			3,
			2,
			3,
			2,
			3
		],
		"11": [
			0,
			1,
			2,
			3,
			3
		],
		"12": [
			3,
			2,
			1,
			0,
			0
		],
		"13": [
			1,
			2,
			3,
			2,
			1
		],
		"14": [
			2,
			1,
			0,
			1,
			2
		],
		"15": [
			1,
			2,
			2,
			2,
			1
		]
	},
	"symbols": {
		"H1": {
			"paytable": [
				{
					"3": 7.5
				},
				{
					"4": 15.0
				},
				{
					"5": 20.0
				}
			]
		},
		"H2": {
			"paytable": [
				{
					"3": 5.0
				},
				{
					"4": 10.0
				},
				{
					"5": 15.0
				}
			]
		},
		"H3": {
			"paytable": [
				{
					"3": 3.0
				},
				{
					"4": 5.0
				},
				{
					"5": 10.0
				}
			]
		},
		"H4": {
			"paytable": [
				{
					"3": 2.0
				},
				{
					"4": 4.0
				},
				{
					"5": 8.0
				}
			]
		},
		"L1": {
			"paytable": [
				{
					"3": 0.4
				},
				{
					"4": 1.5
				},
				{
					"5": 4.0
				}
			]
		},
		"L2": {
			"paytable": [
				{
					"3": 0.4
				},
				{
					"4": 1.5
				},
				{
					"5": 4.0
				}
			]
		},
		"L3": {
			"paytable": [
				{
					"3": 0.3
				},
				{
					"4": 1.0
				},
				{
					"5": 3.0
				}
			]
		},
		"L4": {
			"paytable": [
				{
					"3": 0.3
				},
				{
					"4": 1.0
				},
				{
					"5": 3.0
				}
			]
		},
		"S": {
			"special_properties": [
				"scatter"
			]
		},
		"SS": {
			"special_properties": [
				"scatter"
			]
		},
		"W": {
			"special_properties": [
				"wild",
				"multiplier"
			]
		}
	},
	"paddingReels": {
		"basegame": [
			[
				{
					"name": "L3"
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
					"name": "H1"
				},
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
					"name": "H4"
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
				},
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
					"name": "H4"
				},
				{
					"name": "H4"
				},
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
					"name": "H4"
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
					"name": "L3"
				},
				{
					"name": "H2"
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
					"name": "L3"
				},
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
					"name": "H3"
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
					"name": "L2"
				},
				{
					"name": "L2"
				},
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
					"name": "H1"
				},
				{
					"name": "H4"
				},
				{
					"name": "H4"
				},
				{
					"name": "L3"
				},
				{
					"name": "SS"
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
					"name": "L4"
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
					"name": "L4"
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
					"name": "L3"
				},
				{
					"name": "L2"
				},
				{
					"name": "L2"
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
				},
				{
					"name": "L1"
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
					"name": "H4"
				},
				{
					"name": "L4"
				},
				{
					"name": "L4"
				},
				{
					"name": "H3"
				},
				{
					"name": "H1"
				},
				{
					"name": "H1"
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
					"name": "H3"
				},
				{
					"name": "H3"
				},
				{
					"name": "H1"
				},
				{
					"name": "H3"
				},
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
					"name": "H3"
				},
				{
					"name": "H3"
				},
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
					"name": "H3"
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
					"name": "L3"
				},
				{
					"name": "L4"
				},
				{
					"name": "L3"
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
				},
				{
					"name": "L4"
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
					"name": "L1"
				},
				{
					"name": "L2"
				},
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
					"name": "H2"
				},
				{
					"name": "L1"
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
					"name": "H1"
				},
				{
					"name": "H1"
				},
				{
					"name": "SS"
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
				},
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
					"name": "H1"
				},
				{
					"name": "H1"
				},
				{
					"name": "L4"
				},
				{
					"name": "H4"
				},
				{
					"name": "S"
				},
				{
					"name": "H2"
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
					"name": "L3"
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
					"name": "L4"
				},
				{
					"name": "L4"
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
					"name": "H1"
				},
				{
					"name": "H1"
				},
				{
					"name": "H1"
				},
				{
					"name": "H3"
				},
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
					"name": "L1"
				},
				{
					"name": "L3"
				},
				{
					"name": "L4"
				},
				{
					"name": "S"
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
					"name": "H2"
				},
				{
					"name": "H2"
				},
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
					"name": "H3"
				},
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
					"name": "H4"
				},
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
					"name": "L3"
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
					"name": "L3"
				},
				{
					"name": "L3"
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
					"name": "L3"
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
					"name": "H1"
				},
				{
					"name": "H4"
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
					"name": "H4"
				},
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
					"name": "L1"
				},
				{
					"name": "L1"
				},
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
					"name": "L3"
				},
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
					"name": "L1"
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
					"name": "H1"
				},
				{
					"name": "L4"
				},
				{
					"name": "L1"
				},
				{
					"name": "S"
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
					"name": "H1"
				},
				{
					"name": "L4"
				},
				{
					"name": "L4"
				},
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
					"name": "L4"
				},
				{
					"name": "L4"
				},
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
					"name": "L3"
				},
				{
					"name": "H4"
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
					"name": "H4"
				},
				{
					"name": "H4"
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
					"name": "L4"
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
					"name": "H4"
				},
				{
					"name": "L4"
				},
				{
					"name": "L4"
				},
				{
					"name": "S"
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
					"name": "L1"
				},
				{
					"name": "L1"
				},
				{
					"name": "L3"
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
					"name": "H2"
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
					"name": "H2"
				},
				{
					"name": "H4"
				},
				{
					"name": "S"
				},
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
					"name": "H2"
				},
				{
					"name": "H2"
				},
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
					"name": "H2"
				},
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
					"name": "H3"
				},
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
					"name": "H4"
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
					"name": "H4"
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
					"name": "H4"
				},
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
					"name": "L2"
				},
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
					"name": "L2"
				},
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
					"name": "L2"
				},
				{
					"name": "L2"
				},
				{
					"name": "L2"
				},
				{
					"name": "SS"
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
				},
				{
					"name": "H4"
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
					"name": "L4"
				},
				{
					"name": "L4"
				},
				{
					"name": "L4"
				},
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
					"name": "H2"
				},
				{
					"name": "H2"
				},
				{
					"name": "H2"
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
					"name": "H4"
				},
				{
					"name": "H4"
				},
				{
					"name": "H1"
				},
				{
					"name": "H4"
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
					"name": "H2"
				},
				{
					"name": "H2"
				},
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
					"name": "H4"
				},
				{
					"name": "S"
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
					"name": "L2"
				},
				{
					"name": "L2"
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
					"name": "H2"
				},
				{
					"name": "H2"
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
					"name": "H1"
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
					"name": "H4"
				},
				{
					"name": "L3"
				},
				{
					"name": "H1"
				},
				{
					"name": "L4"
				},
				{
					"name": "L4"
				},
				{
					"name": "H2"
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
					"name": "L3"
				},
				{
					"name": "L2"
				},
				{
					"name": "L2"
				},
				{
					"name": "L4"
				},
				{
					"name": "L4"
				},
				{
					"name": "H2"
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
				},
				{
					"name": "H2"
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
					"name": "H2"
				},
				{
					"name": "H2"
				},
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
					"name": "H2"
				},
				{
					"name": "H2"
				},
				{
					"name": "H4"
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
					"name": "L1"
				},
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
					"name": "H1"
				},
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
					"name": "H1"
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
					"name": "H1"
				},
				{
					"name": "H2"
				},
				{
					"name": "H2"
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
					"name": "H4"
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
				},
				{
					"name": "L4"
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
					"name": "H4"
				},
				{
					"name": "H4"
				},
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
					"name": "L3"
				},
				{
					"name": "L4"
				},
				{
					"name": "L3"
				},
				{
					"name": "H4"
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
					"name": "H4"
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
					"name": "H1"
				},
				{
					"name": "H1"
				},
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
					"name": "H2"
				},
				{
					"name": "H2"
				},
				{
					"name": "H2"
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
					"name": "L3"
				},
				{
					"name": "H4"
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
					"name": "S"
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
					"name": "H4"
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
					"name": "H3"
				},
				{
					"name": "L4"
				},
				{
					"name": "L4"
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
					"name": "L3"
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
					"name": "H4"
				},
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
					"name": "H1"
				},
				{
					"name": "H1"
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
					"name": "L4"
				},
				{
					"name": "L3"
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
					"name": "H1"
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
					"name": "L1"
				},
				{
					"name": "SS"
				},
				{
					"name": "H1"
				},
				{
					"name": "H1"
				},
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
					"name": "H2"
				},
				{
					"name": "H2"
				},
				{
					"name": "L4"
				},
				{
					"name": "L4"
				},
				{
					"name": "H2"
				},
				{
					"name": "H2"
				},
				{
					"name": "L4"
				},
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
					"name": "L1"
				},
				{
					"name": "L1"
				},
				{
					"name": "SS"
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
					"name": "L4"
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
					"name": "H2"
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
					"name": "L3"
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
					"name": "L4"
				},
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
					"name": "L1"
				},
				{
					"name": "L2"
				},
				{
					"name": "S"
				},
				{
					"name": "H3"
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
					"name": "L4"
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
					"name": "H3"
				},
				{
					"name": "H2"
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
					"name": "S"
				},
				{
					"name": "L4"
				},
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
					"name": "H3"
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
					"name": "H4"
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
					"name": "H4"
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
					"name": "L2"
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
					"name": "L3"
				},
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
					"name": "L1"
				},
				{
					"name": "L1"
				},
				{
					"name": "H3"
				},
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
					"name": "L2"
				},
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
					"name": "L1"
				},
				{
					"name": "L4"
				},
				{
					"name": "L4"
				},
				{
					"name": "H2"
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
				},
				{
					"name": "L4"
				},
				{
					"name": "L4"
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
					"name": "L3"
				},
				{
					"name": "H1"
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
					"name": "L3"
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
					"name": "H3"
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
					"name": "L1"
				},
				{
					"name": "L1"
				},
				{
					"name": "SS"
				},
				{
					"name": "H1"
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
					"name": "L3"
				},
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
					"name": "L1"
				},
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
					"name": "L4"
				},
				{
					"name": "L4"
				},
				{
					"name": "L4"
				},
				{
					"name": "H2"
				},
				{
					"name": "H3"
				},
				{
					"name": "L3"
				},
				{
					"name": "L2"
				},
				{
					"name": "S"
				},
				{
					"name": "L1"
				},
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
					"name": "L2"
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
				},
				{
					"name": "L2"
				},
				{
					"name": "L2"
				},
				{
					"name": "L4"
				},
				{
					"name": "L4"
				},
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
					"name": "L3"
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
				},
				{
					"name": "H3"
				},
				{
					"name": "H3"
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
					"name": "L3"
				},
				{
					"name": "H1"
				},
				{
					"name": "H1"
				},
				{
					"name": "H3"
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
					"name": "L3"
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
					"name": "L3"
				},
				{
					"name": "L1"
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
					"name": "H3"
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
					"name": "L2"
				},
				{
					"name": "L2"
				},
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
					"name": "L2"
				},
				{
					"name": "H3"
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
					"name": "L4"
				},
				{
					"name": "L4"
				},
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
				},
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
					"name": "L3"
				},
				{
					"name": "L3"
				},
				{
					"name": "H2"
				},
				{
					"name": "L3"
				},
				{
					"name": "L4"
				},
				{
					"name": "H3"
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
					"name": "H1"
				},
				{
					"name": "H1"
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
					"name": "H3"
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
					"name": "L4"
				},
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
					"name": "H3"
				},
				{
					"name": "H4"
				},
				{
					"name": "H4"
				},
				{
					"name": "SS"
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
					"name": "H2"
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
				},
				{
					"name": "L1"
				},
				{
					"name": "H3"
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
					"name": "S"
				},
				{
					"name": "L4"
				},
				{
					"name": "H2"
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
					"name": "L4"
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
					"name": "L3"
				},
				{
					"name": "L4"
				},
				{
					"name": "H3"
				},
				{
					"name": "H2"
				},
				{
					"name": "H2"
				},
				{
					"name": "L4"
				},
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
				},
				{
					"name": "L3"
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
					"name": "L4"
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
					"name": "H3"
				},
				{
					"name": "H2"
				},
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
					"name": "H4"
				},
				{
					"name": "H4"
				},
				{
					"name": "L1"
				},
				{
					"name": "L3"
				},
				{
					"name": "L2"
				},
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
					"name": "SS"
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
				},
				{
					"name": "H4"
				},
				{
					"name": "H4"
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
					"name": "H4"
				},
				{
					"name": "H2"
				},
				{
					"name": "H2"
				},
				{
					"name": "H1"
				},
				{
					"name": "H1"
				},
				{
					"name": "L4"
				},
				{
					"name": "L4"
				},
				{
					"name": "H4"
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
					"name": "L2"
				},
				{
					"name": "H1"
				},
				{
					"name": "H1"
				},
				{
					"name": "H3"
				},
				{
					"name": "H2"
				},
				{
					"name": "H4"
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
					"name": "L2"
				},
				{
					"name": "L2"
				},
				{
					"name": "L4"
				},
				{
					"name": "L4"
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
				},
				{
					"name": "L4"
				},
				{
					"name": "H4"
				},
				{
					"name": "H1"
				},
				{
					"name": "L4"
				},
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
					"name": "H3"
				},
				{
					"name": "H3"
				},
				{
					"name": "L4"
				},
				{
					"name": "L3"
				},
				{
					"name": "H4"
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
					"name": "L1"
				},
				{
					"name": "L1"
				},
				{
					"name": "S"
				},
				{
					"name": "H3"
				},
				{
					"name": "H3"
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
				},
				{
					"name": "L1"
				},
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
					"name": "L1"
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
					"name": "L3"
				},
				{
					"name": "SS"
				},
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
					"name": "L1"
				},
				{
					"name": "L4"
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
					"name": "L1"
				},
				{
					"name": "H2"
				},
				{
					"name": "L3"
				},
				{
					"name": "L3"
				},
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
					"name": "L4"
				},
				{
					"name": "L4"
				},
				{
					"name": "L4"
				},
				{
					"name": "H2"
				},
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
					"name": "L2"
				},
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
					"name": "H4"
				},
				{
					"name": "H3"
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
					"name": "H1"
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
					"name": "H3"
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
					"name": "H4"
				},
				{
					"name": "L1"
				},
				{
					"name": "L4"
				},
				{
					"name": "H3"
				},
				{
					"name": "H2"
				},
				{
					"name": "H2"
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
					"name": "L3"
				},
				{
					"name": "L4"
				},
				{
					"name": "H1"
				},
				{
					"name": "L4"
				},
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
					"name": "L1"
				},
				{
					"name": "H1"
				},
				{
					"name": "L4"
				},
				{
					"name": "L3"
				},
				{
					"name": "H1"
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
					"name": "L1"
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
					"name": "S"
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
					"name": "L4"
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
					"name": "L3"
				},
				{
					"name": "L3"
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
					"name": "L1"
				},
				{
					"name": "L4"
				},
				{
					"name": "H2"
				},
				{
					"name": "L3"
				},
				{
					"name": "H3"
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
					"name": "H3"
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
					"name": "H2"
				},
				{
					"name": "H2"
				},
				{
					"name": "L3"
				},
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
					"name": "H3"
				},
				{
					"name": "H3"
				},
				{
					"name": "H3"
				},
				{
					"name": "H2"
				},
				{
					"name": "L4"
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
					"name": "L3"
				},
				{
					"name": "L3"
				},
				{
					"name": "H2"
				},
				{
					"name": "L1"
				},
				{
					"name": "L2"
				},
				{
					"name": "H1"
				},
				{
					"name": "H3"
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
					"name": "H4"
				},
				{
					"name": "L3"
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
					"name": "H2"
				},
				{
					"name": "H1"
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
					"name": "H3"
				},
				{
					"name": "L4"
				},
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
					"name": "H4"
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
					"name": "SS"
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
					"name": "H2"
				},
				{
					"name": "H1"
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
					"name": "L4"
				},
				{
					"name": "L4"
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
					"name": "H2"
				},
				{
					"name": "H2"
				},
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
					"name": "L3"
				},
				{
					"name": "L3"
				},
				{
					"name": "H2"
				},
				{
					"name": "H2"
				},
				{
					"name": "SS"
				},
				{
					"name": "L2"
				},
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
					"name": "L4"
				},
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
					"name": "L1"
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
					"name": "L4"
				},
				{
					"name": "H2"
				},
				{
					"name": "H2"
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
					"name": "H4"
				},
				{
					"name": "H4"
				},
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
					"name": "L1"
				},
				{
					"name": "L1"
				},
				{
					"name": "H3"
				},
				{
					"name": "H1"
				},
				{
					"name": "L3"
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
					"name": "L3"
				},
				{
					"name": "L2"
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
					"name": "L2"
				},
				{
					"name": "L2"
				},
				{
					"name": "H3"
				},
				{
					"name": "SS"
				},
				{
					"name": "L4"
				},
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
					"name": "H4"
				},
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
					"name": "L4"
				},
				{
					"name": "H3"
				},
				{
					"name": "L3"
				},
				{
					"name": "L3"
				},
				{
					"name": "H2"
				},
				{
					"name": "H2"
				},
				{
					"name": "L4"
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
					"name": "L3"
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
					"name": "H3"
				},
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
				},
				{
					"name": "H3"
				},
				{
					"name": "H3"
				},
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
					"name": "L3"
				},
				{
					"name": "H4"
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
					"name": "H1"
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
					"name": "H4"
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
					"name": "L2"
				},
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
					"name": "H3"
				},
				{
					"name": "L4"
				},
				{
					"name": "H3"
				},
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
					"name": "L4"
				},
				{
					"name": "L4"
				},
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
					"name": "H3"
				},
				{
					"name": "L4"
				},
				{
					"name": "L4"
				},
				{
					"name": "H1"
				},
				{
					"name": "H1"
				},
				{
					"name": "H3"
				},
				{
					"name": "H3"
				},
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
					"name": "H4"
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
					"name": "H2"
				},
				{
					"name": "SS"
				},
				{
					"name": "L2"
				},
				{
					"name": "H3"
				},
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
					"name": "H3"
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
					"name": "H1"
				},
				{
					"name": "L4"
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
					"name": "L4"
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
					"name": "L3"
				},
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
					"name": "L4"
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
					"name": "H3"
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
				},
				{
					"name": "L4"
				},
				{
					"name": "L1"
				},
				{
					"name": "H1"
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
					"name": "H3"
				},
				{
					"name": "H3"
				},
				{
					"name": "L3"
				},
				{
					"name": "H4"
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
					"name": "L3"
				},
				{
					"name": "L4"
				},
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
					"name": "H2"
				},
				{
					"name": "H2"
				},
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
					"name": "L4"
				},
				{
					"name": "H4"
				},
				{
					"name": "H3"
				},
				{
					"name": "S"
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
					"name": "L2"
				},
				{
					"name": "L2"
				},
				{
					"name": "L4"
				},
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
					"name": "L1"
				},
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
					"name": "L4"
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
					"name": "H4"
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
					"name": "L1"
				},
				{
					"name": "H2"
				},
				{
					"name": "H2"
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
					"name": "L4"
				},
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
					"name": "H4"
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
				},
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
					"name": "H2"
				},
				{
					"name": "H2"
				},
				{
					"name": "H2"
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
					"name": "H4"
				},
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
					"name": "H4"
				},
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
					"name": "H2"
				},
				{
					"name": "L4"
				},
				{
					"name": "L4"
				},
				{
					"name": "H2"
				},
				{
					"name": "H2"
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
					"name": "S"
				},
				{
					"name": "H4"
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
					"name": "H3"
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
					"name": "H2"
				},
				{
					"name": "L3"
				},
				{
					"name": "SS"
				},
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
					"name": "H4"
				},
				{
					"name": "L3"
				},
				{
					"name": "L4"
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
					"name": "L1"
				},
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
					"name": "L1"
				},
				{
					"name": "L1"
				},
				{
					"name": "L3"
				},
				{
					"name": "H1"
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
					"name": "H1"
				},
				{
					"name": "H1"
				},
				{
					"name": "H1"
				},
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
					"name": "H2"
				},
				{
					"name": "H2"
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
					"name": "H2"
				},
				{
					"name": "L1"
				},
				{
					"name": "L1"
				},
				{
					"name": "H1"
				},
				{
					"name": "H3"
				},
				{
					"name": "H3"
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
					"name": "L4"
				},
				{
					"name": "H1"
				},
				{
					"name": "H1"
				},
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
					"name": "S"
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
					"name": "H2"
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
					"name": "H2"
				},
				{
					"name": "H4"
				},
				{
					"name": "L4"
				},
				{
					"name": "L2"
				}
			]
		],
		"freegame": [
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
					"name": "H4"
				},
				{
					"name": "H3"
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
					"name": "L1"
				},
				{
					"name": "L1"
				},
				{
					"name": "L1"
				},
				{
					"name": "H1"
				},
				{
					"name": "S"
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
					"name": "L3"
				},
				{
					"name": "L3"
				},
				{
					"name": "H2"
				},
				{
					"name": "H2"
				},
				{
					"name": "L4"
				},
				{
					"name": "L4"
				},
				{
					"name": "S"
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
					"name": "L3"
				},
				{
					"name": "L4"
				},
				{
					"name": "L4"
				},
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
					"name": "L3"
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
					"name": "L4"
				},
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
					"name": "L3"
				},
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
					"name": "H4"
				},
				{
					"name": "H4"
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
					"name": "L2"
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
					"name": "L4"
				},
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
					"name": "S"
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
					"name": "L2"
				},
				{
					"name": "L2"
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
					"name": "W"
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
					"name": "H3"
				},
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
					"name": "L4"
				},
				{
					"name": "H4"
				},
				{
					"name": "H4"
				},
				{
					"name": "S"
				},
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
					"name": "L3"
				},
				{
					"name": "L2"
				},
				{
					"name": "L2"
				},
				{
					"name": "L3"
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
					"name": "L4"
				},
				{
					"name": "H4"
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
					"name": "H4"
				},
				{
					"name": "L3"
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
					"name": "L3"
				},
				{
					"name": "L3"
				},
				{
					"name": "L1"
				},
				{
					"name": "L4"
				},
				{
					"name": "H2"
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
					"name": "H1"
				},
				{
					"name": "H4"
				},
				{
					"name": "H4"
				},
				{
					"name": "L4"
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
					"name": "H3"
				},
				{
					"name": "H3"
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
					"name": "L4"
				},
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
					"name": "H3"
				},
				{
					"name": "H4"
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
					"name": "H3"
				},
				{
					"name": "H3"
				},
				{
					"name": "H4"
				},
				{
					"name": "S"
				},
				{
					"name": "L4"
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
				},
				{
					"name": "L4"
				},
				{
					"name": "L4"
				},
				{
					"name": "H2"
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
					"name": "H4"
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
					"name": "L2"
				},
				{
					"name": "L1"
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
					"name": "L4"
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
					"name": "H1"
				},
				{
					"name": "H1"
				},
				{
					"name": "L2"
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
					"name": "H3"
				},
				{
					"name": "H1"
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
					"name": "L1"
				},
				{
					"name": "L2"
				},
				{
					"name": "H1"
				},
				{
					"name": "L4"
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
				},
				{
					"name": "H4"
				},
				{
					"name": "L3"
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
				},
				{
					"name": "H1"
				},
				{
					"name": "L1"
				},
				{
					"name": "L2"
				},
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
					"name": "H3"
				},
				{
					"name": "H3"
				},
				{
					"name": "S"
				},
				{
					"name": "L4"
				},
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
					"name": "L4"
				},
				{
					"name": "H1"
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
					"name": "H1"
				},
				{
					"name": "H1"
				},
				{
					"name": "S"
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
					"name": "H2"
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
					"name": "H3"
				},
				{
					"name": "H3"
				},
				{
					"name": "L3"
				},
				{
					"name": "H2"
				},
				{
					"name": "H3"
				},
				{
					"name": "L1"
				},
				{
					"name": "H4"
				},
				{
					"name": "SS"
				},
				{
					"name": "L1"
				},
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
					"name": "L3"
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
					"name": "H4"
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
				},
				{
					"name": "L2"
				},
				{
					"name": "L4"
				},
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
					"name": "H4"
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
					"name": "L4"
				},
				{
					"name": "L4"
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
					"name": "L4"
				},
				{
					"name": "L3"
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
					"name": "H1"
				},
				{
					"name": "H4"
				},
				{
					"name": "H4"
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
				},
				{
					"name": "L1"
				},
				{
					"name": "L1"
				},
				{
					"name": "H1"
				},
				{
					"name": "H1"
				},
				{
					"name": "L4"
				},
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
					"name": "SS"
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
					"name": "H1"
				},
				{
					"name": "H1"
				},
				{
					"name": "L1"
				},
				{
					"name": "L3"
				},
				{
					"name": "H4"
				},
				{
					"name": "L3"
				},
				{
					"name": "W"
				},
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
					"name": "L4"
				},
				{
					"name": "L1"
				},
				{
					"name": "H1"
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
					"name": "S"
				},
				{
					"name": "H4"
				},
				{
					"name": "L1"
				},
				{
					"name": "L2"
				},
				{
					"name": "H1"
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
					"name": "L1"
				},
				{
					"name": "H1"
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
					"name": "S"
				},
				{
					"name": "L1"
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
					"name": "H4"
				},
				{
					"name": "H4"
				},
				{
					"name": "H2"
				},
				{
					"name": "H2"
				},
				{
					"name": "SS"
				},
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
					"name": "L4"
				},
				{
					"name": "H2"
				},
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
					"name": "L2"
				},
				{
					"name": "L3"
				},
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
					"name": "L1"
				},
				{
					"name": "L1"
				},
				{
					"name": "L1"
				},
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
					"name": "L4"
				},
				{
					"name": "L4"
				},
				{
					"name": "H1"
				},
				{
					"name": "H1"
				},
				{
					"name": "H3"
				},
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
					"name": "L2"
				},
				{
					"name": "H2"
				},
				{
					"name": "H2"
				},
				{
					"name": "H1"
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
					"name": "L1"
				},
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
					"name": "L1"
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
					"name": "L1"
				},
				{
					"name": "L1"
				},
				{
					"name": "L2"
				},
				{
					"name": "H4"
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
					"name": "L1"
				},
				{
					"name": "SS"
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
					"name": "L2"
				},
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
					"name": "L2"
				},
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
					"name": "L1"
				},
				{
					"name": "L4"
				},
				{
					"name": "H1"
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
					"name": "S"
				},
				{
					"name": "L2"
				},
				{
					"name": "L4"
				},
				{
					"name": "L4"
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
					"name": "L1"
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
					"name": "L2"
				},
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
					"name": "W"
				},
				{
					"name": "L1"
				},
				{
					"name": "L1"
				},
				{
					"name": "H2"
				},
				{
					"name": "H4"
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
					"name": "H4"
				},
				{
					"name": "H1"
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
					"name": "L1"
				},
				{
					"name": "H4"
				},
				{
					"name": "S"
				},
				{
					"name": "L3"
				},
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
					"name": "H2"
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
					"name": "L2"
				},
				{
					"name": "L1"
				},
				{
					"name": "S"
				},
				{
					"name": "H2"
				},
				{
					"name": "H2"
				},
				{
					"name": "L1"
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
					"name": "L1"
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
					"name": "H4"
				},
				{
					"name": "H4"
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
					"name": "L3"
				},
				{
					"name": "L3"
				},
				{
					"name": "L3"
				},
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
					"name": "L3"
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
				},
				{
					"name": "L1"
				},
				{
					"name": "L2"
				},
				{
					"name": "L3"
				},
				{
					"name": "H1"
				},
				{
					"name": "L4"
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
					"name": "L3"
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
					"name": "L1"
				},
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
					"name": "L2"
				},
				{
					"name": "L1"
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
					"name": "L2"
				},
				{
					"name": "L2"
				},
				{
					"name": "H1"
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
					"name": "H2"
				},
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
					"name": "H2"
				},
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
					"name": "L1"
				},
				{
					"name": "L2"
				},
				{
					"name": "L2"
				},
				{
					"name": "S"
				},
				{
					"name": "L1"
				},
				{
					"name": "L3"
				},
				{
					"name": "L2"
				},
				{
					"name": "H1"
				},
				{
					"name": "L2"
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
					"name": "S"
				},
				{
					"name": "H4"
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
					"name": "L2"
				},
				{
					"name": "H1"
				},
				{
					"name": "H1"
				},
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
					"name": "L2"
				},
				{
					"name": "H2"
				},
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
					"name": "H2"
				},
				{
					"name": "L4"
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
					"name": "H3"
				},
				{
					"name": "L2"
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
					"name": "H1"
				},
				{
					"name": "H4"
				},
				{
					"name": "H2"
				},
				{
					"name": "L3"
				},
				{
					"name": "L3"
				},
				{
					"name": "H2"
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
					"name": "L1"
				},
				{
					"name": "L1"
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
					"name": "L3"
				},
				{
					"name": "L3"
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
					"name": "H4"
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
					"name": "L3"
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
					"name": "L3"
				},
				{
					"name": "L3"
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
					"name": "H3"
				},
				{
					"name": "L2"
				},
				{
					"name": "H2"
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
					"name": "H4"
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
					"name": "L4"
				},
				{
					"name": "L4"
				},
				{
					"name": "L1"
				},
				{
					"name": "L3"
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
					"name": "L1"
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
					"name": "H2"
				},
				{
					"name": "W"
				},
				{
					"name": "L4"
				},
				{
					"name": "L4"
				},
				{
					"name": "H2"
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
				},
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
					"name": "S"
				},
				{
					"name": "L2"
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
					"name": "S"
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
					"name": "H4"
				},
				{
					"name": "H3"
				},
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
					"name": "H3"
				},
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
					"name": "L1"
				},
				{
					"name": "L1"
				},
				{
					"name": "SS"
				},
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
					"name": "H3"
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
					"name": "H2"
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
					"name": "H3"
				},
				{
					"name": "H3"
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
					"name": "L4"
				},
				{
					"name": "L3"
				},
				{
					"name": "L2"
				},
				{
					"name": "H2"
				},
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
					"name": "S"
				},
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
					"name": "L2"
				},
				{
					"name": "H4"
				},
				{
					"name": "H2"
				},
				{
					"name": "H2"
				},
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
					"name": "H4"
				},
				{
					"name": "H4"
				},
				{
					"name": "SS"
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
					"name": "L2"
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
					"name": "H4"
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
					"name": "H2"
				},
				{
					"name": "H2"
				},
				{
					"name": "H2"
				},
				{
					"name": "L4"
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
					"name": "H3"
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
					"name": "L3"
				},
				{
					"name": "L2"
				},
				{
					"name": "H3"
				},
				{
					"name": "L1"
				},
				{
					"name": "L4"
				},
				{
					"name": "H3"
				},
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
					"name": "H3"
				},
				{
					"name": "H4"
				},
				{
					"name": "L4"
				},
				{
					"name": "H3"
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
					"name": "H2"
				},
				{
					"name": "L3"
				},
				{
					"name": "H1"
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
					"name": "W"
				},
				{
					"name": "H1"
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
					"name": "L1"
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
					"name": "L3"
				},
				{
					"name": "H3"
				},
				{
					"name": "L1"
				},
				{
					"name": "SS"
				},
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
					"name": "L2"
				},
				{
					"name": "L1"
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
				},
				{
					"name": "L4"
				},
				{
					"name": "H2"
				},
				{
					"name": "L3"
				},
				{
					"name": "L3"
				},
				{
					"name": "H2"
				},
				{
					"name": "H2"
				},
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
					"name": "L2"
				},
				{
					"name": "L3"
				},
				{
					"name": "L2"
				},
				{
					"name": "H2"
				},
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
					"name": "H2"
				},
				{
					"name": "H2"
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
					"name": "H3"
				},
				{
					"name": "L1"
				},
				{
					"name": "S"
				},
				{
					"name": "H2"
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
					"name": "H2"
				},
				{
					"name": "H2"
				},
				{
					"name": "L1"
				},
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
					"name": "H2"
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
					"name": "H2"
				},
				{
					"name": "L3"
				},
				{
					"name": "H3"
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
					"name": "L3"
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
					"name": "H4"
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
					"name": "L3"
				},
				{
					"name": "L2"
				},
				{
					"name": "L4"
				},
				{
					"name": "H1"
				},
				{
					"name": "H1"
				},
				{
					"name": "SS"
				},
				{
					"name": "L2"
				},
				{
					"name": "L4"
				},
				{
					"name": "L4"
				},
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
					"name": "H3"
				},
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
					"name": "L2"
				},
				{
					"name": "L3"
				},
				{
					"name": "SS"
				},
				{
					"name": "L1"
				},
				{
					"name": "H2"
				},
				{
					"name": "H1"
				},
				{
					"name": "L2"
				},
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
					"name": "L3"
				},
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
					"name": "L2"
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
					"name": "L2"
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
					"name": "L3"
				},
				{
					"name": "L2"
				},
				{
					"name": "L3"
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
					"name": "H4"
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
					"name": "H4"
				},
				{
					"name": "H1"
				},
				{
					"name": "S"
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
					"name": "L2"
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
					"name": "L1"
				},
				{
					"name": "L1"
				},
				{
					"name": "H3"
				},
				{
					"name": "L3"
				},
				{
					"name": "L2"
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
					"name": "L1"
				},
				{
					"name": "L1"
				},
				{
					"name": "L1"
				},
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
					"name": "H4"
				},
				{
					"name": "H1"
				},
				{
					"name": "L1"
				},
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
					"name": "L4"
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
					"name": "S"
				},
				{
					"name": "H3"
				},
				{
					"name": "L1"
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
					"name": "H4"
				},
				{
					"name": "H1"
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
					"name": "H1"
				},
				{
					"name": "H1"
				},
				{
					"name": "L4"
				},
				{
					"name": "H3"
				},
				{
					"name": "L4"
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
					"name": "H4"
				},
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
					"name": "H4"
				},
				{
					"name": "H1"
				},
				{
					"name": "H3"
				},
				{
					"name": "H3"
				},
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
					"name": "SS"
				},
				{
					"name": "H2"
				},
				{
					"name": "L4"
				},
				{
					"name": "H1"
				},
				{
					"name": "H1"
				},
				{
					"name": "H2"
				},
				{
					"name": "L3"
				},
				{
					"name": "W"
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
					"name": "L4"
				},
				{
					"name": "S"
				},
				{
					"name": "H3"
				},
				{
					"name": "L3"
				},
				{
					"name": "L3"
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
					"name": "L1"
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
					"name": "H3"
				},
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
					"name": "H4"
				},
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
					"name": "H3"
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
					"name": "H3"
				},
				{
					"name": "L2"
				},
				{
					"name": "H4"
				},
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
					"name": "L4"
				},
				{
					"name": "L4"
				},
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
					"name": "L1"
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
					"name": "H3"
				},
				{
					"name": "L1"
				},
				{
					"name": "S"
				},
				{
					"name": "H2"
				},
				{
					"name": "H2"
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
					"name": "H3"
				},
				{
					"name": "L2"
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
					"name": "H3"
				},
				{
					"name": "L1"
				},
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
					"name": "H3"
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
					"name": "L1"
				},
				{
					"name": "H2"
				},
				{
					"name": "H2"
				},
				{
					"name": "S"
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
					"name": "L4"
				},
				{
					"name": "L4"
				},
				{
					"name": "L4"
				},
				{
					"name": "H3"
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
					"name": "L3"
				},
				{
					"name": "L2"
				},
				{
					"name": "L2"
				},
				{
					"name": "L4"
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
					"name": "H4"
				},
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
					"name": "L1"
				},
				{
					"name": "H4"
				},
				{
					"name": "H4"
				},
				{
					"name": "S"
				},
				{
					"name": "H1"
				},
				{
					"name": "H4"
				},
				{
					"name": "H3"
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
					"name": "H3"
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
					"name": "L4"
				},
				{
					"name": "L1"
				},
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
					"name": "L4"
				},
				{
					"name": "L2"
				},
				{
					"name": "L1"
				},
				{
					"name": "H4"
				},
				{
					"name": "L2"
				},
				{
					"name": "L4"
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
					"name": "L1"
				},
				{
					"name": "L4"
				},
				{
					"name": "S"
				},
				{
					"name": "H1"
				},
				{
					"name": "H1"
				},
				{
					"name": "L1"
				},
				{
					"name": "H1"
				},
				{
					"name": "H1"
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
				},
				{
					"name": "L4"
				},
				{
					"name": "H3"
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
					"name": "L1"
				},
				{
					"name": "L1"
				},
				{
					"name": "L1"
				},
				{
					"name": "H2"
				},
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
					"name": "L2"
				},
				{
					"name": "L1"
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
					"name": "H4"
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
				},
				{
					"name": "L1"
				},
				{
					"name": "H2"
				},
				{
					"name": "L3"
				},
				{
					"name": "L3"
				},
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
					"name": "H1"
				},
				{
					"name": "H1"
				},
				{
					"name": "W"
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
					"name": "L3"
				},
				{
					"name": "L3"
				},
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
					"name": "H1"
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
					"name": "L1"
				},
				{
					"name": "L1"
				},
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
					"name": "H1"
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
				},
				{
					"name": "L2"
				},
				{
					"name": "S"
				},
				{
					"name": "H3"
				},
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
					"name": "H3"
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
					"name": "L4"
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
					"name": "H2"
				},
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
					"name": "H3"
				},
				{
					"name": "L3"
				},
				{
					"name": "L3"
				},
				{
					"name": "H1"
				},
				{
					"name": "L3"
				},
				{
					"name": "H2"
				},
				{
					"name": "L4"
				},
				{
					"name": "L3"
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
				},
				{
					"name": "H4"
				},
				{
					"name": "H1"
				},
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
					"name": "L1"
				},
				{
					"name": "H1"
				},
				{
					"name": "H1"
				},
				{
					"name": "H3"
				},
				{
					"name": "L4"
				},
				{
					"name": "H2"
				},
				{
					"name": "H4"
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
					"name": "SS"
				},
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
					"name": "H3"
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
					"name": "H2"
				},
				{
					"name": "H2"
				},
				{
					"name": "H4"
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
					"name": "H2"
				},
				{
					"name": "H2"
				},
				{
					"name": "H1"
				},
				{
					"name": "L1"
				},
				{
					"name": "H3"
				},
				{
					"name": "S"
				},
				{
					"name": "L2"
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
					"name": "L3"
				},
				{
					"name": "L3"
				},
				{
					"name": "H2"
				},
				{
					"name": "S"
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
					"name": "L4"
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
					"name": "H4"
				},
				{
					"name": "H4"
				},
				{
					"name": "H4"
				},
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
					"name": "L1"
				},
				{
					"name": "L3"
				},
				{
					"name": "L3"
				},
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
					"name": "H2"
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
					"name": "L2"
				},
				{
					"name": "L2"
				},
				{
					"name": "H1"
				},
				{
					"name": "L4"
				},
				{
					"name": "L4"
				},
				{
					"name": "H4"
				},
				{
					"name": "H3"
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
				},
				{
					"name": "H3"
				},
				{
					"name": "H3"
				},
				{
					"name": "H1"
				},
				{
					"name": "L2"
				},
				{
					"name": "H4"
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
					"name": "H3"
				},
				{
					"name": "L4"
				},
				{
					"name": "L1"
				},
				{
					"name": "H1"
				},
				{
					"name": "L4"
				},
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
					"name": "L3"
				},
				{
					"name": "L3"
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
					"name": "L2"
				},
				{
					"name": "L2"
				},
				{
					"name": "S"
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
					"name": "L4"
				},
				{
					"name": "L1"
				},
				{
					"name": "L1"
				},
				{
					"name": "H1"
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
					"name": "L1"
				},
				{
					"name": "L4"
				},
				{
					"name": "L3"
				},
				{
					"name": "H1"
				},
				{
					"name": "L4"
				},
				{
					"name": "L4"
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
				},
				{
					"name": "H1"
				},
				{
					"name": "H2"
				},
				{
					"name": "L3"
				},
				{
					"name": "H2"
				},
				{
					"name": "H1"
				},
				{
					"name": "H1"
				},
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
					"name": "L2"
				},
				{
					"name": "L2"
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
					"name": "H1"
				},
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
					"name": "H3"
				},
				{
					"name": "L2"
				},
				{
					"name": "L2"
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
					"name": "H3"
				},
				{
					"name": "H1"
				},
				{
					"name": "L2"
				},
				{
					"name": "W"
				},
				{
					"name": "H1"
				},
				{
					"name": "H1"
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
					"name": "H3"
				},
				{
					"name": "H2"
				},
				{
					"name": "H1"
				},
				{
					"name": "H2"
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
					"name": "L1"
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
					"name": "H1"
				},
				{
					"name": "H1"
				},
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
					"name": "L3"
				},
				{
					"name": "L1"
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
					"name": "L1"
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
					"name": "L3"
				},
				{
					"name": "S"
				},
				{
					"name": "L2"
				},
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
					"name": "L4"
				},
				{
					"name": "L2"
				},
				{
					"name": "H3"
				},
				{
					"name": "S"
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
				},
				{
					"name": "L4"
				},
				{
					"name": "H2"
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
					"name": "H2"
				},
				{
					"name": "L1"
				},
				{
					"name": "S"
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
					"name": "L4"
				},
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
					"name": "L3"
				},
				{
					"name": "L3"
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
					"name": "H4"
				},
				{
					"name": "H4"
				},
				{
					"name": "H2"
				},
				{
					"name": "H2"
				},
				{
					"name": "L4"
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
					"name": "L2"
				},
				{
					"name": "L2"
				},
				{
					"name": "S"
				},
				{
					"name": "L2"
				},
				{
					"name": "H3"
				},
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
					"name": "H3"
				},
				{
					"name": "H4"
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
					"name": "L2"
				},
				{
					"name": "L2"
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
					"name": "H3"
				},
				{
					"name": "H3"
				},
				{
					"name": "S"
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
					"name": "H3"
				},
				{
					"name": "L2"
				},
				{
					"name": "L2"
				},
				{
					"name": "H1"
				},
				{
					"name": "H1"
				},
				{
					"name": "H2"
				},
				{
					"name": "W"
				},
				{
					"name": "H1"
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
					"name": "L3"
				}
			]
		]
	}
};
