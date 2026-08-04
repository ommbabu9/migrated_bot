class ChiefDecision:

    def __init__(self, log):
        self.log = log

    def decide(
        self,
        brain=None,
        hybrid=None,
        momentum=None,
        flow=None,
        confidence=0,
        thesis_score=None,
    ):
        # ===== THESIS PRIORITY V2 =====
        thesis_priority = None

        if thesis_score is not None:

            if thesis_score >= 6:
                thesis_priority = "HOLD"

            elif thesis_score <= 3:
                thesis_priority = "EXIT"



        votes = []

        for x in (brain, hybrid, momentum, flow):
            if x:
                votes.append(x)

        hold = votes.count("HOLD")
        exit_ = votes.count("EXIT")
        entry = votes.count("ENTRY")

        if exit_ >= 2:
            final = "EXIT"
        elif entry >= 2:
            final = "ENTRY"
        else:
            final = "HOLD"

        # ===== THESIS PRIORITY V2 =====
        if thesis_priority == "EXIT":
            final = "EXIT"

        elif thesis_priority == "HOLD" and final != "EXIT":
            final = "HOLD"

        self.log(
            "CHIEF",
            f"🧠 BRAIN={brain} "
            f"HYBRID={hybrid} "
            f"MOM={momentum} "
            f"FLOW={flow} "
            f"FINAL={final} "
            f"CONF={confidence}"
        )

        return final


if __name__ == "__main__":
    print("Chief Decision Ready")
