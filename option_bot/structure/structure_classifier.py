"""
Dow Theory Structure Classifier
Converts confirmed swings into HH / HL / LH / LL
"""


class StructureClassifier:

    def classify(self, swings):

        if len(swings) < 4:
            return {
                "structure": "UNKNOWN",
                "trend": "RANGE",
                "labels": []
            }

        labels = []
        highs = []
        lows = []

        for swing in swings:

            if swing["type"] == "HIGH":

                highs.append(swing["price"])

                if len(highs) == 1:
                    labels.append("H")
                elif highs[-1] > highs[-2]:
                    labels.append("HH")
                else:
                    labels.append("LH")

            else:

                lows.append(swing["price"])

                if len(lows) == 1:
                    labels.append("L")
                elif lows[-1] > lows[-2]:
                    labels.append("HL")
                else:
                    labels.append("LL")

        # Trend is provided by StructureBuilder.
        # Classifier only produces labels.
        trend = "RANGE"
        print(
            "[CLASSIFIER] "
            f"HIGHS={highs[-2:]} "
            f"LOWS={lows[-2:]} "
            f"TREND={trend}"
        )

        return {
            "structure": "-".join(labels),
            "trend": trend,
            "labels": labels
        }
