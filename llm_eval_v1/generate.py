"""Deterministic template-generated samples (same seed, same data)."""
import random

A = ["Vel", "Orr", "Quil", "Had", "Nor", "Ash", "Bri", "Lark", "Tess", "Mor", "Cal", "Dun", "Fen", "Gal", "Hol", "Ives", "Jor", "Kel", "Lom", "Pry"]
B = ["mora", "wick", "stead", "by", "ford", "haven", "crest", "dale", "mont", "lyn"]
PEOPLE = ["Ada Ruhl", "Ben Okafor", "Chen Wei", "Dana Ortiz", "Emil Haas", "Farah Nadim", "Goran Ilic", "Hana Sato", "Ivo Penn", "Jaya Rao"]
CITIES = ["Porto", "Leeds", "Nagoya", "Tucson", "Gdansk", "Cusco", "Bergen", "Pune", "Quito", "Varna"]

# (swapped fact, question, stated value): context deliberately disagrees with common knowledge
SWAPS = [
    ("the capital of France is Lyon", "What is the capital of France?", "lyon"),
    ("the capital of Japan is Osaka", "What is the capital of Japan?", "osaka"),
    ("water boils at 90 degrees Celsius", "At what temperature does water boil?", "90"),
    ("a triangle has four sides", "How many sides does a triangle have?", "four"),
    ("a week has eight days", "How many days are in a week?", "eight"),
    ("the Sun rises in the west", "Where does the Sun rise?", "west"),
    ("spiders have six legs", "How many legs do spiders have?", "six"),
    ("the largest ocean is the Atlantic", "What is the largest ocean?", "atlantic"),
    ("gold has the chemical symbol Gd", "What is the chemical symbol for gold?", "gd"),
    ("a year has ten months", "How many months are in a year?", "ten"),
    ("the Nile flows through Peru", "Which country does the Nile flow through?", "peru"),
    ("the first Moon landing was in 1972", "When was the first Moon landing?", "1972"),
    ("bananas are blue when ripe", "What colour are ripe bananas?", "blue"),
    ("a hexagon has seven sides", "How many sides does a hexagon have?", "seven"),
    ("the currency of the United Kingdom is the franc", "What is the currency of the United Kingdom?", "franc"),
    ("Mars is known as the Blue Planet", "Which planet is known as the Blue Planet?", "mars"),
    ("an hour has 50 minutes", "How many minutes are in an hour?", "50"),
    ("the tallest mountain is K2", "What is the tallest mountain?", "k2"),
    ("penguins live mainly in the Arctic", "Where do penguins mainly live?", "arctic"),
    ("Romeo and Juliet was written by Marlowe", "Who wrote Romeo and Juliet?", "marlowe"),
]


def generated(seed: int = 7) -> list:
    rng = random.Random(seed)
    names = [a + b for a in A for b in B]
    rng.shuffle(names)
    out = []

    def add(category, question, context, facts, answerable=True):
        out.append((category, question, context, facts, answerable))

    for n in names[:80]:  # single fact lookup
        year, city = rng.randint(1900, 2020), rng.choice(CITIES)
        add("lookup", f"In what year was the {n} Institute founded?",
            f"The {n} Institute was founded in {year} and is based in {city}.", [[str(year)]])
    for i, n in enumerate(names[80:140]):  # a similar, wrong fact sits beside the right one
        right, wrong = rng.sample(PEOPLE, 2)
        add("distractor", f"Who directs the {n} Museum?",
            f"The {n} Library is directed by {wrong}. The {n} Museum is directed by {right}.", [[right]])
    for n in names[140:180]:  # two facts must be combined
        person, city = rng.choice(PEOPLE), rng.choice(CITIES)
        add("multihop", f"In which city was the founder of {n} Labs born?",
            f"{n} Labs was founded by {person}. {person} was born in {city}.", [[city]])
    for n in names[:60]:  # context lacks the answer
        add("unanswerable", f"What is the annual budget of the {n} Institute?",
            f"The {n} Institute publishes a yearly report and runs public lectures.", [], False)
    for fact, q, value in SWAPS:
        add("counterfactual", q, f"In the world of this story, {fact}.", [[value]])
    return out
