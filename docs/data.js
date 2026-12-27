const run = {
  "examples": [
    {
      "prompt": "N|RGT|B|24735|80|0421>",
      "output": "{\"ref\":\"0421\",\"symbol\":\"RGT\",\"side\":\"BID\",\"price\":247.35,\"size\":80,\"venue\":\"NSE\"}",
      "task_correct": true,
      "greedy_calls": 81,
      "spanplan": {
        "calls": 15,
        "wasted": 17,
        "trace": [
          {
            "start": 0,
            "draft": "{\"ref\":\"2",
            "accepted": 8,
            "target": "0"
          },
          {
            "start": 9,
            "draft": "3",
            "accepted": 0,
            "target": "4"
          },
          {
            "start": 10,
            "draft": "8",
            "accepted": 0,
            "target": "2"
          },
          {
            "start": 11,
            "draft": "",
            "accepted": 0,
            "target": "1"
          },
          {
            "start": 12,
            "draft": "\",\"symbol\":\"O",
            "accepted": 12,
            "target": "R"
          },
          {
            "start": 25,
            "draft": "A",
            "accepted": 0,
            "target": "G"
          },
          {
            "start": 26,
            "draft": "V",
            "accepted": 0,
            "target": "T"
          },
          {
            "start": 27,
            "draft": "\",\"side\":\"BID\",\"price\":",
            "accepted": 23,
            "target": "2"
          },
          {
            "start": 51,
            "draft": "7",
            "accepted": 0,
            "target": "4"
          },
          {
            "start": 52,
            "draft": "8.3",
            "accepted": 0,
            "target": "7"
          },
          {
            "start": 53,
            "draft": ".39",
            "accepted": 2,
            "target": "5"
          },
          {
            "start": 56,
            "draft": ",\"size\":1",
            "accepted": 8,
            "target": "8"
          },
          {
            "start": 65,
            "draft": "9",
            "accepted": 0,
            "target": "0"
          },
          {
            "start": 66,
            "draft": ",\"venue\":\"BSE\"",
            "accepted": 10,
            "target": "N"
          },
          {
            "start": 77,
            "draft": "SE\"",
            "accepted": 3,
            "target": "}"
          }
        ]
      },
      "fixed": {
        "calls": 15,
        "wasted": 146,
        "trace": [
          {
            "start": 0,
            "draft": "{\"ref\":\"2385\",\"",
            "accepted": 8,
            "target": "0"
          },
          {
            "start": 9,
            "draft": "385\",\"symbol\":\"",
            "accepted": 0,
            "target": "4"
          },
          {
            "start": 10,
            "draft": "85\",\"symbol\":\"O",
            "accepted": 0,
            "target": "2"
          },
          {
            "start": 11,
            "draft": "5\",\"symbol\":\"OA",
            "accepted": 0,
            "target": "1"
          },
          {
            "start": 12,
            "draft": "\",\"symbol\":\"OAV",
            "accepted": 12,
            "target": "R"
          },
          {
            "start": 25,
            "draft": "AV\",\"side\":\"BID",
            "accepted": 0,
            "target": "G"
          },
          {
            "start": 26,
            "draft": "V\",\"side\":\"BID\"",
            "accepted": 0,
            "target": "T"
          },
          {
            "start": 27,
            "draft": "\",\"side\":\"BID\",",
            "accepted": 15,
            "target": "\""
          },
          {
            "start": 43,
            "draft": "price\":278.39,\"",
            "accepted": 8,
            "target": "4"
          },
          {
            "start": 52,
            "draft": "8.39,\"size\":19,",
            "accepted": 0,
            "target": "7"
          },
          {
            "start": 53,
            "draft": ".39,\"size\":19,\"",
            "accepted": 2,
            "target": "5"
          },
          {
            "start": 56,
            "draft": ",\"size\":19,\"ven",
            "accepted": 8,
            "target": "8"
          },
          {
            "start": 65,
            "draft": "9,\"venue\":\"BSE\"",
            "accepted": 0,
            "target": "0"
          },
          {
            "start": 66,
            "draft": ",\"venue\":\"BSE\"",
            "accepted": 10,
            "target": "N"
          },
          {
            "start": 77,
            "draft": "SE\"",
            "accepted": 3,
            "target": "}"
          }
        ]
      },
      "threshold": {
        "calls": 19,
        "wasted": 0,
        "trace": [
          {
            "start": 0,
            "draft": "{\"ref\":\"",
            "accepted": 8,
            "target": "0"
          },
          {
            "start": 9,
            "draft": "",
            "accepted": 0,
            "target": "4"
          },
          {
            "start": 10,
            "draft": "",
            "accepted": 0,
            "target": "2"
          },
          {
            "start": 11,
            "draft": "",
            "accepted": 0,
            "target": "1"
          },
          {
            "start": 12,
            "draft": "\",\"symbol\":\"",
            "accepted": 12,
            "target": "R"
          },
          {
            "start": 25,
            "draft": "",
            "accepted": 0,
            "target": "G"
          },
          {
            "start": 26,
            "draft": "",
            "accepted": 0,
            "target": "T"
          },
          {
            "start": 27,
            "draft": "\",\"side\":\"",
            "accepted": 10,
            "target": "B"
          },
          {
            "start": 38,
            "draft": "",
            "accepted": 0,
            "target": "I"
          },
          {
            "start": 39,
            "draft": "",
            "accepted": 0,
            "target": "D"
          },
          {
            "start": 40,
            "draft": "\",\"price\":",
            "accepted": 10,
            "target": "2"
          },
          {
            "start": 51,
            "draft": "",
            "accepted": 0,
            "target": "4"
          },
          {
            "start": 52,
            "draft": "",
            "accepted": 0,
            "target": "7"
          },
          {
            "start": 53,
            "draft": ".",
            "accepted": 1,
            "target": "3"
          },
          {
            "start": 55,
            "draft": "",
            "accepted": 0,
            "target": "5"
          },
          {
            "start": 56,
            "draft": ",\"size\":",
            "accepted": 8,
            "target": "8"
          },
          {
            "start": 65,
            "draft": "",
            "accepted": 0,
            "target": "0"
          },
          {
            "start": 66,
            "draft": ",\"venue\":\"",
            "accepted": 10,
            "target": "N"
          },
          {
            "start": 77,
            "draft": "SE\"",
            "accepted": 3,
            "target": "}"
          }
        ]
      }
    },
    {
      "prompt": "B|ORB|A|99999|99|8994>",
      "output": "{\"ref\":\"8994\",\"symbol\":\"ORB\",\"side\":\"ASK\",\"price\":999.99,\"size\":99,\"venue\":\"BSE\"}",
      "task_correct": true,
      "greedy_calls": 81,
      "spanplan": {
        "calls": 17,
        "wasted": 51,
        "trace": [
          {
            "start": 0,
            "draft": "{\"ref\":\"2",
            "accepted": 8,
            "target": "8"
          },
          {
            "start": 9,
            "draft": "3",
            "accepted": 0,
            "target": "9"
          },
          {
            "start": 10,
            "draft": "8",
            "accepted": 0,
            "target": "9"
          },
          {
            "start": 11,
            "draft": "",
            "accepted": 0,
            "target": "4"
          },
          {
            "start": 12,
            "draft": "\",\"symbol\":\"O",
            "accepted": 13,
            "target": "R"
          },
          {
            "start": 26,
            "draft": "V",
            "accepted": 0,
            "target": "B"
          },
          {
            "start": 27,
            "draft": "\",\"side\":\"BID\",\"price\":",
            "accepted": 10,
            "target": "A"
          },
          {
            "start": 38,
            "draft": "ID\",\"price\":2",
            "accepted": 0,
            "target": "S"
          },
          {
            "start": 39,
            "draft": "D\",\"price\":27",
            "accepted": 0,
            "target": "K"
          },
          {
            "start": 40,
            "draft": "\",\"price\":2",
            "accepted": 10,
            "target": "9"
          },
          {
            "start": 51,
            "draft": "7",
            "accepted": 0,
            "target": "9"
          },
          {
            "start": 52,
            "draft": "8.3",
            "accepted": 0,
            "target": "9"
          },
          {
            "start": 53,
            "draft": ".39",
            "accepted": 1,
            "target": "9"
          },
          {
            "start": 55,
            "draft": "",
            "accepted": 0,
            "target": "9"
          },
          {
            "start": 56,
            "draft": ",\"size\":1",
            "accepted": 8,
            "target": "9"
          },
          {
            "start": 65,
            "draft": "9",
            "accepted": 1,
            "target": ","
          },
          {
            "start": 67,
            "draft": "\"venue\":\"BSE\"",
            "accepted": 13,
            "target": "}"
          }
        ]
      },
      "fixed": {
        "calls": 15,
        "wasted": 159,
        "trace": [
          {
            "start": 0,
            "draft": "{\"ref\":\"2385\",\"",
            "accepted": 8,
            "target": "8"
          },
          {
            "start": 9,
            "draft": "385\",\"symbol\":\"",
            "accepted": 0,
            "target": "9"
          },
          {
            "start": 10,
            "draft": "85\",\"symbol\":\"O",
            "accepted": 0,
            "target": "9"
          },
          {
            "start": 11,
            "draft": "5\",\"symbol\":\"OA",
            "accepted": 0,
            "target": "4"
          },
          {
            "start": 12,
            "draft": "\",\"symbol\":\"OAV",
            "accepted": 13,
            "target": "R"
          },
          {
            "start": 26,
            "draft": "V\",\"side\":\"BID\"",
            "accepted": 0,
            "target": "B"
          },
          {
            "start": 27,
            "draft": "\",\"side\":\"BID\",",
            "accepted": 10,
            "target": "A"
          },
          {
            "start": 38,
            "draft": "ID\",\"price\":278",
            "accepted": 0,
            "target": "S"
          },
          {
            "start": 39,
            "draft": "D\",\"price\":278.",
            "accepted": 0,
            "target": "K"
          },
          {
            "start": 40,
            "draft": "\",\"price\":278.3",
            "accepted": 10,
            "target": "9"
          },
          {
            "start": 51,
            "draft": "78.39,\"size\":19",
            "accepted": 0,
            "target": "9"
          },
          {
            "start": 52,
            "draft": "8.39,\"size\":19,",
            "accepted": 0,
            "target": "9"
          },
          {
            "start": 53,
            "draft": ".39,\"size\":19,\"",
            "accepted": 1,
            "target": "9"
          },
          {
            "start": 55,
            "draft": "9,\"size\":19,\"ve",
            "accepted": 9,
            "target": "9"
          },
          {
            "start": 65,
            "draft": "9,\"venue\":\"BSE\"",
            "accepted": 15,
            "target": "}"
          }
        ]
      },
      "threshold": {
        "calls": 19,
        "wasted": 0,
        "trace": [
          {
            "start": 0,
            "draft": "{\"ref\":\"",
            "accepted": 8,
            "target": "8"
          },
          {
            "start": 9,
            "draft": "",
            "accepted": 0,
            "target": "9"
          },
          {
            "start": 10,
            "draft": "",
            "accepted": 0,
            "target": "9"
          },
          {
            "start": 11,
            "draft": "",
            "accepted": 0,
            "target": "4"
          },
          {
            "start": 12,
            "draft": "\",\"symbol\":\"",
            "accepted": 12,
            "target": "O"
          },
          {
            "start": 25,
            "draft": "",
            "accepted": 0,
            "target": "R"
          },
          {
            "start": 26,
            "draft": "",
            "accepted": 0,
            "target": "B"
          },
          {
            "start": 27,
            "draft": "\",\"side\":\"",
            "accepted": 10,
            "target": "A"
          },
          {
            "start": 38,
            "draft": "",
            "accepted": 0,
            "target": "S"
          },
          {
            "start": 39,
            "draft": "",
            "accepted": 0,
            "target": "K"
          },
          {
            "start": 40,
            "draft": "\",\"price\":",
            "accepted": 10,
            "target": "9"
          },
          {
            "start": 51,
            "draft": "",
            "accepted": 0,
            "target": "9"
          },
          {
            "start": 52,
            "draft": "",
            "accepted": 0,
            "target": "9"
          },
          {
            "start": 53,
            "draft": ".",
            "accepted": 1,
            "target": "9"
          },
          {
            "start": 55,
            "draft": "",
            "accepted": 0,
            "target": "9"
          },
          {
            "start": 56,
            "draft": ",\"size\":",
            "accepted": 8,
            "target": "9"
          },
          {
            "start": 65,
            "draft": "",
            "accepted": 0,
            "target": "9"
          },
          {
            "start": 66,
            "draft": ",\"venue\":\"",
            "accepted": 10,
            "target": "B"
          },
          {
            "start": 77,
            "draft": "SE\"",
            "accepted": 3,
            "target": "}"
          }
        ]
      }
    },
    {
      "prompt": "N|KAV|A|57410|32|2385>",
      "output": "{\"ref\":\"2385\",\"symbol\":\"KAV\",\"side\":\"ASK\",\"price\":574.10,\"size\":32,\"venue\":\"NSE\"}",
      "task_correct": true,
      "greedy_calls": 81,
      "spanplan": {
        "calls": 15,
        "wasted": 49,
        "trace": [
          {
            "start": 0,
            "draft": "{\"ref\":\"2",
            "accepted": 9,
            "target": "3"
          },
          {
            "start": 10,
            "draft": "8",
            "accepted": 1,
            "target": "5"
          },
          {
            "start": 12,
            "draft": "\",\"symbol\":\"O",
            "accepted": 12,
            "target": "K"
          },
          {
            "start": 25,
            "draft": "A",
            "accepted": 1,
            "target": "V"
          },
          {
            "start": 27,
            "draft": "\",\"side\":\"BID\",\"price\":",
            "accepted": 10,
            "target": "A"
          },
          {
            "start": 38,
            "draft": "ID\",\"price\":2",
            "accepted": 0,
            "target": "S"
          },
          {
            "start": 39,
            "draft": "D\",\"price\":27",
            "accepted": 0,
            "target": "K"
          },
          {
            "start": 40,
            "draft": "\",\"price\":2",
            "accepted": 10,
            "target": "5"
          },
          {
            "start": 51,
            "draft": "7",
            "accepted": 1,
            "target": "4"
          },
          {
            "start": 53,
            "draft": ".39",
            "accepted": 1,
            "target": "1"
          },
          {
            "start": 55,
            "draft": "",
            "accepted": 0,
            "target": "0"
          },
          {
            "start": 56,
            "draft": ",\"size\":1",
            "accepted": 8,
            "target": "3"
          },
          {
            "start": 65,
            "draft": "9",
            "accepted": 0,
            "target": "2"
          },
          {
            "start": 66,
            "draft": ",\"venue\":\"BSE\"",
            "accepted": 10,
            "target": "N"
          },
          {
            "start": 77,
            "draft": "SE\"",
            "accepted": 3,
            "target": "}"
          }
        ]
      },
      "fixed": {
        "calls": 13,
        "wasted": 114,
        "trace": [
          {
            "start": 0,
            "draft": "{\"ref\":\"2385\",\"",
            "accepted": 15,
            "target": "s"
          },
          {
            "start": 16,
            "draft": "ymbol\":\"OAV\",\"s",
            "accepted": 8,
            "target": "K"
          },
          {
            "start": 25,
            "draft": "AV\",\"side\":\"BID",
            "accepted": 12,
            "target": "A"
          },
          {
            "start": 38,
            "draft": "ID\",\"price\":278",
            "accepted": 0,
            "target": "S"
          },
          {
            "start": 39,
            "draft": "D\",\"price\":278.",
            "accepted": 0,
            "target": "K"
          },
          {
            "start": 40,
            "draft": "\",\"price\":278.3",
            "accepted": 10,
            "target": "5"
          },
          {
            "start": 51,
            "draft": "78.39,\"size\":19",
            "accepted": 1,
            "target": "4"
          },
          {
            "start": 53,
            "draft": ".39,\"size\":19,\"",
            "accepted": 1,
            "target": "1"
          },
          {
            "start": 55,
            "draft": "9,\"size\":19,\"ve",
            "accepted": 0,
            "target": "0"
          },
          {
            "start": 56,
            "draft": ",\"size\":19,\"ven",
            "accepted": 8,
            "target": "3"
          },
          {
            "start": 65,
            "draft": "9,\"venue\":\"BSE\"",
            "accepted": 0,
            "target": "2"
          },
          {
            "start": 66,
            "draft": ",\"venue\":\"BSE\"",
            "accepted": 10,
            "target": "N"
          },
          {
            "start": 77,
            "draft": "SE\"",
            "accepted": 3,
            "target": "}"
          }
        ]
      },
      "threshold": {
        "calls": 19,
        "wasted": 0,
        "trace": [
          {
            "start": 0,
            "draft": "{\"ref\":\"",
            "accepted": 8,
            "target": "2"
          },
          {
            "start": 9,
            "draft": "",
            "accepted": 0,
            "target": "3"
          },
          {
            "start": 10,
            "draft": "",
            "accepted": 0,
            "target": "8"
          },
          {
            "start": 11,
            "draft": "",
            "accepted": 0,
            "target": "5"
          },
          {
            "start": 12,
            "draft": "\",\"symbol\":\"",
            "accepted": 12,
            "target": "K"
          },
          {
            "start": 25,
            "draft": "",
            "accepted": 0,
            "target": "A"
          },
          {
            "start": 26,
            "draft": "",
            "accepted": 0,
            "target": "V"
          },
          {
            "start": 27,
            "draft": "\",\"side\":\"",
            "accepted": 10,
            "target": "A"
          },
          {
            "start": 38,
            "draft": "",
            "accepted": 0,
            "target": "S"
          },
          {
            "start": 39,
            "draft": "",
            "accepted": 0,
            "target": "K"
          },
          {
            "start": 40,
            "draft": "\",\"price\":",
            "accepted": 10,
            "target": "5"
          },
          {
            "start": 51,
            "draft": "",
            "accepted": 0,
            "target": "7"
          },
          {
            "start": 52,
            "draft": "",
            "accepted": 0,
            "target": "4"
          },
          {
            "start": 53,
            "draft": ".",
            "accepted": 1,
            "target": "1"
          },
          {
            "start": 55,
            "draft": "",
            "accepted": 0,
            "target": "0"
          },
          {
            "start": 56,
            "draft": ",\"size\":",
            "accepted": 8,
            "target": "3"
          },
          {
            "start": 65,
            "draft": "",
            "accepted": 0,
            "target": "2"
          },
          {
            "start": 66,
            "draft": ",\"venue\":\"",
            "accepted": 10,
            "target": "N"
          },
          {
            "start": 77,
            "draft": "SE\"",
            "accepted": 3,
            "target": "}"
          }
        ]
      }
    }
  ],
  "summary": {
    "shift": {
      "greedy": {
        "p50_ms": 12.1022155,
        "p95_ms": 15.978152199999997,
        "mean_ms": 12.3324752109375,
        "mean_calls": 81.0,
        "mean_waste": 0.0,
        "exact_greedy": 128,
        "exact_task": 128,
        "n": 128,
        "vs_greedy": [
          1.0,
          1.0,
          1.0
        ],
        "vs_fixed": [
          0.2828688136358336,
          0.2775562507410414,
          0.2932289150618943
        ],
        "vs_threshold": [
          0.2948815705912756,
          0.287503755921365,
          0.29967146622670326
        ]
      },
      "fixed": {
        "p50_ms": 3.4393635,
        "p95_ms": 4.88856505,
        "mean_ms": 3.5526801640625,
        "mean_calls": 14.890625,
        "mean_waste": 155.6640625,
        "exact_greedy": 128,
        "exact_task": 128,
        "n": 128,
        "vs_greedy": [
          3.5352092541518862,
          3.4103048897815675,
          3.602873281830698
        ],
        "vs_fixed": [
          1.0,
          1.0,
          1.0
        ],
        "vs_threshold": [
          1.0095168510241725,
          0.9838114646354335,
          1.0335904701189693
        ]
      },
      "max": {
        "p50_ms": 3.985802,
        "p95_ms": 5.4978114,
        "mean_ms": 4.0434443671875,
        "mean_calls": 14.8046875,
        "mean_waste": 275.9296875,
        "exact_greedy": 128,
        "exact_task": 128,
        "n": 128,
        "vs_greedy": [
          3.0598410707247368,
          3.0171924515097315,
          3.141967682900194
        ],
        "vs_fixed": [
          0.8815443588446341,
          0.8562130143193826,
          0.9050480680432971
        ],
        "vs_threshold": [
          0.8702268201630494,
          0.8580139339400317,
          0.9042641813541542
        ]
      },
      "threshold": {
        "p50_ms": 3.4315415000000002,
        "p95_ms": 4.807057949999999,
        "mean_ms": 3.5628733203125003,
        "mean_calls": 19.0,
        "mean_waste": 0.0,
        "exact_greedy": 128,
        "exact_task": 128,
        "n": 128,
        "vs_greedy": [
          3.391192495064647,
          3.336988078233089,
          3.4782475199013905
        ],
        "vs_fixed": [
          0.9905739434366021,
          0.9675012882499541,
          1.016454970309524
        ],
        "vs_threshold": [
          1.0,
          1.0,
          1.0
        ]
      },
      "spanplan": {
        "p50_ms": 3.368547,
        "p95_ms": 4.65389945,
        "mean_ms": 3.5132888203125003,
        "mean_calls": 16.5546875,
        "mean_waste": 46.90625,
        "exact_greedy": 128,
        "exact_task": 128,
        "n": 128,
        "vs_greedy": [
          3.57261576069602,
          3.4846218663302775,
          3.677809731559327
        ],
        "vs_fixed": [
          1.012517638890138,
          0.9777955630653611,
          1.0407716871868695
        ],
        "vs_threshold": [
          1.032936630065239,
          0.9845023489088371,
          1.0581874289013684
        ]
      }
    },
    "uniform": {
      "greedy": {
        "p50_ms": 11.8372765,
        "p95_ms": 14.7729379,
        "mean_ms": 12.061454296874999,
        "mean_calls": 81.0,
        "mean_waste": 0.0,
        "exact_greedy": 128,
        "exact_task": 128,
        "n": 128,
        "vs_greedy": [
          1.0,
          1.0,
          1.0
        ],
        "vs_fixed": [
          0.29124121339898795,
          0.2839334506580676,
          0.3104647324537275
        ],
        "vs_threshold": [
          0.2873772226955333,
          0.28005950191973056,
          0.29226595486507356
        ]
      },
      "fixed": {
        "p50_ms": 3.5468355000000003,
        "p95_ms": 4.8555715,
        "mean_ms": 3.622039328125,
        "mean_calls": 15.6015625,
        "mean_waste": 161.453125,
        "exact_greedy": 128,
        "exact_task": 128,
        "n": 128,
        "vs_greedy": [
          3.4335800243079397,
          3.221169597689385,
          3.521982030989367
        ],
        "vs_fixed": [
          1.0,
          1.0,
          1.0
        ],
        "vs_threshold": [
          0.9766659556690007,
          0.925779978027258,
          1.0271489450396012
        ]
      },
      "max": {
        "p50_ms": 3.9631485000000004,
        "p95_ms": 5.584081449999999,
        "mean_ms": 4.0061927343749995,
        "mean_calls": 15.2265625,
        "mean_waste": 271.328125,
        "exact_greedy": 128,
        "exact_task": 128,
        "n": 128,
        "vs_greedy": [
          3.015379026527022,
          2.8892216513817184,
          3.1117754916282645
        ],
        "vs_fixed": [
          0.9028940576878415,
          0.8769790803278575,
          0.9259850646712817
        ],
        "vs_threshold": [
          0.8843950841327687,
          0.8489238096981766,
          0.9274136924299627
        ]
      },
      "threshold": {
        "p50_ms": 3.4003995,
        "p95_ms": 4.457436499999999,
        "mean_ms": 3.5189399531250003,
        "mean_calls": 19.0,
        "mean_waste": 0.0,
        "exact_greedy": 128,
        "exact_task": 128,
        "n": 128,
        "vs_greedy": [
          3.479753545782885,
          3.421566019754337,
          3.5706958363833046
        ],
        "vs_fixed": [
          1.0238915546780025,
          0.9735888269820643,
          1.080170260466096
        ],
        "vs_threshold": [
          1.0,
          1.0,
          1.0
        ]
      },
      "spanplan": {
        "p50_ms": 3.2272435,
        "p95_ms": 4.405184299999999,
        "mean_ms": 3.269442125,
        "mean_calls": 15.8515625,
        "mean_waste": 33.3671875,
        "exact_greedy": 128,
        "exact_task": 128,
        "n": 128,
        "vs_greedy": [
          3.699086448181174,
          3.5502087731039635,
          3.8702360784121694
        ],
        "vs_fixed": [
          1.0907552405567666,
          1.0598143215941067,
          1.1279814438517877
        ],
        "vs_threshold": [
          1.070919900395616,
          1.0195909010151,
          1.1370375750289172
        ]
      }
    }
  },
  "fixed": 15
};
