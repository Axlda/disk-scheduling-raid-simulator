"""Teammate 2 maintains research presets and independently verifies sources."""

WORKLOADS = {
    "Mishra (2012) · Case 1": {
        "source": "https://research.ijcaonline.org/volume47/number13/pxc3880298.pdf#page=2",
        "requests": [80, 50, 30, 40, 5, 10],
        "start_head": 20,
        "max_track": 100,
        "direction": "up",
        "expected": {},
    },
        "Bhoi et al. ODSA (2012) · Case 1": {
        "source": "https://arxiv.org/pdf/1403.0334",
        "requests": [25, 10, 151, 170, 62, 46, 74, 111],
        "start_head": 45,
        "max_track": 180,
        "direction": "up",
        "expected": {"FCFS": 384, "ODSA": 195},
    },
    "Bhoi et al. ODSA (2012) · Case 2": {
        "source": "https://arxiv.org/pdf/1403.0334",
        "requests": [16, 75, 24, 21, 30, 80, 116, 63],
        "start_head": 66,
        "max_track": 180,
        "direction": "up",
        "expected": {"FCFS": 311, "ODSA": 150},
    },
    "Bhoi et al. ODSA (2012) · Case 3": {
        "source": "https://arxiv.org/pdf/1403.0334",
        "requests": [25, 33, 54, 64, 40, 90, 110, 160],
        "start_head": 125,
        "max_track": 180,
        "direction": "up",
        "expected": {"FCFS": 283, "ODSA": 170},
    },
    "Elnaas & Sullabi (2024) · Sample I": {
        "source": "https://ijeit.misuratau.edu.ly/index.php/ijeit/article/view/485",
        "requests": [89, 183, 37, 122, 14, 124, 65, 67],
        "start_head": 53,
        "max_track": 199,
        "direction": "up",
        # The paper reports 177, but its own method gives 53->14->183 = 208.
        "expected": {"FCFS": 640, "Elnaas & Sullabi (2024)": 208},
    },
    "Elnaas & Sullabi (2024) · Sample II": {
        "source": "https://ijeit.misuratau.edu.ly/index.php/ijeit/article/view/485",
        "requests": [100, 180, 40, 120, 20, 130, 60, 70],
        "start_head": 59,
        "max_track": 200,
        "direction": "up",
        "expected": {"FCFS": 631, "Elnaas & Sullabi (2024)": 199},
    },
    "Elnaas & Sullabi (2024) · Sample III": {
        "source": "https://ijeit.misuratau.edu.ly/index.php/ijeit/article/view/485",
        "requests": [354, 703, 477, 882, 692, 510, 783, 987, 648, 641,
                     390, 120, 656, 72, 320, 601, 236, 580, 302, 383],
        "start_head": 354,
        "max_track": 1024,
        "direction": "up",
        "expected": {"Elnaas & Sullabi (2024)": 1197},
    },

}
