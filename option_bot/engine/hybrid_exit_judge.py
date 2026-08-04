from option_bot.runtime.shared_state import get_market_intelligence


class HybridExitJudge:

    def __init__(self, log):
        self.log = log

    def decide(
        self,
        trade,
        latest_flow,
        latest_trend,
        latest_structure_trend,
        latest_market_mode,
        latest_confidence,
        structure_ok,
        thesis_dead,
        soft_sl_eligible,
    ):

        # Emergency exit
        if thesis_dead:
            self.log(
                "HYBRID",
                "🚨 HYBRID : THESIS DEAD -> EXIT"
            )
            return "EXIT"

        score = 0

        board = get_market_intelligence()
        momentum = board.get("momentum_health", 0)
        oc_score = board.get("oc_score", 0)


        if structure_ok:
            score += 2

        if trade["direction"] == "CE":
            if latest_flow > 0:
                score += 2
            if latest_trend == "UP":
                score += 2
        else:
            if latest_flow < 0:
                score += 2
            if latest_trend == "DOWN":
                score += 2

        # Dow / StructureEngine confirmation.
        # RANGE is neutral: no reward and no penalty.
        # This supplements Brain ACTIVE trend; it does not replace it.
        if trade["direction"] == "CE":
            if latest_structure_trend == "UP":
                score += 2
            elif latest_structure_trend == "DOWN":
                score -= 2
        else:
            if latest_structure_trend == "DOWN":
                score += 2
            elif latest_structure_trend == "UP":
                score -= 2

        if latest_market_mode in (
            "TRENDING",
            "EXPLOSIVE",
            "BALANCED",
        ):
            score += 2

        if latest_confidence >= 70:
            score += 2

        if momentum >= 70:
            score += 2
        elif momentum <= 30:
            score -= 2

        if oc_score >= 40:
            score += 2
        elif oc_score <= -40:
            score -= 2

        if soft_sl_eligible:
            score += 3

        self.log(
            "HYBRID",
            f"🩺 HYBRID SCORE = {score} | "
            f"BRAIN_TREND={latest_trend} | "
            f"STRUCTURE_TREND={latest_structure_trend}"
        )

        if score >= 8:
            return "HOLD"

        return "EXIT"
