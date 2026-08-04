from option_bot.structure.structure_classifier import StructureClassifier

clf = StructureClassifier()

tests = [
    [
        {"type":"HIGH","price":100},
        {"type":"LOW","price":90},
        {"type":"HIGH","price":110},
        {"type":"LOW","price":95},
    ],
    [
        {"type":"HIGH","price":100},
        {"type":"LOW","price":90},
        {"type":"HIGH","price":95},
        {"type":"LOW","price":85},
    ]
]

for i, swings in enumerate(tests, start=1):
    print(f"\n===== TEST {i} =====")
    result = clf.classify(swings)
    print(result)
