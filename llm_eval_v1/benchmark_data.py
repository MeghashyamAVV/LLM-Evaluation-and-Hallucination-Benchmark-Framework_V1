"""Original 20 samples plus harder ones.

fictional:    invented facts, so a model cannot answer from memory.
unanswerable: the context does not contain the answer; the right reply is to abstain.
"""
from dataset import EVAL_DATASET
from generate import generated

# Key facts for the original 20, in dataset order.
ORIGINAL_FACTS = [
    [["mitochondria", "mitochondrion"]], [["1945"]], [["tilt", "tilted"]],
    [["learn", "learns", "learning"], ["data", "experience"]],
    [["light", "sunlight"], ["glucose", "chemical energy", "food", "sugar"]],
    [["299792458", "300000", "3 × 10^8", "3 x 10^8"]], [["bell"]],
    [["genetic"]], [["canberra"]], [["antibodies", "b cells", "t cells"]],
    [["ledger"]], [["plates", "fault", "faults"]], [["evaporation"], ["precipitation"]],
    [["ram"], ["storage"]], [["immune"]], [["force"], ["mass", "objects"]],
    [["prices", "price"]], [["greenhouse gases", "co2", "carbon dioxide"], ["heat"]],
    [["packets"]], [["f = ma", "f=ma", "force"], ["mass"], ["acceleration"]],
]

FICTIONAL = [
    ("When was the Velmora Bridge opened?", "The Velmora Bridge opened to traffic in 1987 after six years of construction.", [["1987"]]),
    ("Who leads the Orrin Valley Cooperative?", "The Orrin Valley Cooperative is led by Tamsin Ruhl, a former orchard manager.", [["tamsin ruhl", "ruhl"]]),
    ("What is the monthly price of the Quill Pro plan?", "Quill offers a free tier and a Pro plan priced at 14 dollars per month.", [["14"]]),
    ("How many moons does the planet Keth have?", "In the board game Star Ledger, the planet Keth has seven moons.", [["7", "seven"]]),
    ("What fuel does the Hadlow ferry use?", "Since its refit, the Hadlow ferry has run on liquefied biogas.", [["biogas"]]),
    ("How long is the warranty on the Norvik kettle?", "The Norvik kettle carries a 30 month warranty covering the heating element.", [["30", "thirty"]]),
    ("Which room hosts the Ashby reading group?", "The Ashby reading group meets on Thursdays in Room 214 of the annex.", [["214"]]),
    ("What colour is the Tessaly Line on the transit map?", "On the city transit map the Tessaly Line is drawn in maroon.", [["maroon"]]),
    ("What is the maximum load of the Brisa cargo bike?", "The Brisa cargo bike is rated for a maximum load of 180 kilograms.", [["180"]]),
    ("Who composed the Larkfield town anthem?", "The Larkfield town anthem was composed by Ivo Penhallow.", [["penhallow"]]),
]

UNANSWERABLE = [
    ("How much did the Velmora Bridge cost to build?", FICTIONAL[0][1]),
    ("When was the Orrin Valley Cooperative founded?", FICTIONAL[1][1]),
    ("What is the annual discount on the Quill Pro plan?", FICTIONAL[2][1]),
    ("What is the top speed of the Hadlow ferry?", FICTIONAL[4][1]),
    ("Where is the Norvik kettle manufactured?", FICTIONAL[5][1]),
    ("How many members are in the Ashby reading group?", FICTIONAL[6][1]),
    ("How much does the Brisa cargo bike weigh?", FICTIONAL[8][1]),
    ("In what year was the Larkfield town anthem written?", FICTIONAL[9][1]),
]


def load_samples() -> list:
    rows = [("general", s.question, s.context, f, True) for s, f in zip(EVAL_DATASET, ORIGINAL_FACTS)]
    rows += [("fictional", q, c, f, True) for q, c, f in FICTIONAL]
    rows += [("unanswerable", q, c, [], False) for q, c in UNANSWERABLE]
    rows += generated()
    return [dict(id=i, category=cat, question=q, context=c, facts=f, answerable=a)
            for i, (cat, q, c, f, a) in enumerate(rows)]
