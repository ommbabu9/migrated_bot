import time
from datetime import datetime

# ====================================================================
# 🛡️ OPTION CHAIN CONFIRMATION (INSTITUTIONAL RISK & VALIDATION LAYER)
# ARCHITECTURE v4.0 - TYPE-SAFE, DECAY READY & BACKWARDS COMPATIBLE
# ====================================================================

class OptionChainConfirmation:

    def confirm(self, analysis: dict) -> dict:
        """
        OptionChainAnalyzer के इंटेलिजेंस पेलोड को वैलिडेट करता है।
        पुराने (Basic PCR) और नए (Institutional Payload) दोनों इनपुट फॉर्मेट्स को सपोर्ट करता है।
        """
        if not analysis:
            return self._get_default_payload()

        # 🔄 BACKWARDS COMPATIBILITY LAYER
        # अगर पुराना कोड सिर्फ pcr भेज रहा है, तो उसे नए आर्किटेक्चर के लिए अडैप्ट करें
        is_legacy_format = "pcr" in analysis and "market_bias_score" not in analysis
        
        if is_legacy_format:
            legacy_pcr = analysis.get("pcr", 1.0)
            # पुराने PCR रूल्स को नए स्कोरिंग इंजन (-100 से +100) में मैप करें
            if legacy_pcr >= 1.10: legacy_score = 50
            elif legacy_pcr <= 0.90: legacy_score = -50
            else: legacy_score = 0
            
            # लेगेसी डेटा को न्यू स्ट्रक्चर में कन्वर्ट करें
            analysis = {
                "market_bias_score": legacy_score,
                "pcr_velocity_5m": 0.0,
                "volume_pcr": legacy_pcr,
                "strike_build_ups": {},
                "support": analysis.get("support"),
                "resistance": analysis.get("resistance"),
                "timestamp": time.time()
            }

        # 1. ⏱️ TYPE-SAFE TIMESTAMP & DECAY CHECK
        current_time = time.time()
        analyzer_timestamp = analysis.get("timestamp")
        
        if isinstance(analyzer_timestamp, datetime):
            snapshot_age_seconds = int(current_time - analyzer_timestamp.timestamp())
        elif isinstance(analyzer_timestamp, (int, float)):
            snapshot_age_seconds = int(current_time - analyzer_timestamp)
        else:
            snapshot_age_seconds = 0  # सेफ फॉलबैक

        # 2. 📉 DYNAMIC DATA QUALITY & STALE TIERS (3-Tier Decay Mode)
        oc_quality_confidence = 100
        age_mode = "FULL"

        if snapshot_age_seconds <= 120:
            age_mode = "FULL"
            oc_quality_confidence = 100
        elif 120 < snapshot_age_seconds <= 240:
            age_mode = "CAUTION_MODE"
            oc_quality_confidence = 50
        else:
            age_mode = "IGNORE"
            oc_quality_confidence = 0

        # 3. 🧠 DICT-BASED BUILD-UP PARSING (Data Sync)
        build_ups_dict = analysis.get("strike_build_ups", {})
        bullish_buildups = 0
        bearish_buildups = 0

        if isinstance(build_ups_dict, dict):
            for strike, modes in build_ups_dict.items():
                if isinstance(modes, dict):
                    ce = modes.get("ce_mode", "").upper()
                    pe = modes.get("pe_mode", "").upper()
                    if "LONG BUILD-UP" in pe or "SHORT BUILD-UP" in ce: bullish_buildups += 1
                    if "LONG BUILD-UP" in ce or "SHORT BUILD-UP" in pe: bearish_buildups += 1

        # 4. 📊 SCORE, VELOCITY & DIRECTION
        score = analysis.get("market_bias_score", 0)
        pcr_velocity = analysis.get("pcr_velocity_5m", 0.0)
        volume_pcr = analysis.get("volume_pcr", 1.0)

        if score >= 25 and pcr_velocity >= 0: direction = "BULLISH"
        elif score <= -25 and pcr_velocity <= 0: direction = "BEARISH"
        else: direction = "NEUTRAL"

        # 5. 📉 CLAMPED ADVISOR BONUS WITH DECAY PENALTY (-8 to +8)
        raw_bonus = int(score / 10)
        confidence_bonus = max(-8, min(8, raw_bonus))
        
        if age_mode == "CAUTION_MODE":
            confidence_bonus = int(confidence_bonus * 0.5)
        elif age_mode == "IGNORE":
            confidence_bonus = 0

        # 6. 🔬 GRANULAR CONDITIONAL REASONS FOR LOGGING
        reason = [f"Age: {snapshot_age_seconds}s ({age_mode})"]
        if is_legacy_format: reason.append("Legacy PCR Parser Active")
        if pcr_velocity > 0: reason.append(f"PCR Rising (Vel: {pcr_velocity:+.2f})")
        if volume_pcr != 1.0: reason.append(f"Vol PCR: {volume_pcr:.2f}x")
        if bullish_buildups > 0: reason.append(f"{bullish_buildups} Bullish Strikes")
        if bearish_buildups > 0: reason.append(f"{bearish_buildups} Bearish Strikes")

        # 7. 🛑 ENTRY & RE-ENTRY PERMISSION (Multi-Variable Engine)
        ce_state, pe_state = "ALLOW", "ALLOW"
        reentry_ce, reentry_pe = "ALLOW", "ALLOW"

        if age_mode != "IGNORE":
            # ENTRY GATING
            if score >= 70: ce_state, pe_state = "ALLOW", "BLOCK"
            elif 40 <= score < 70: ce_state, pe_state = "ALLOW", "CAUTION"
            elif score <= -70: ce_state, pe_state = "BLOCK", "ALLOW"
            elif -70 < score <= -40: ce_state, pe_state = "CAUTION", "ALLOW"

            # RE-ENTRY ENGINE (Score + PCR Velocity Context)
            if score >= 70:
                reentry_ce = "ALLOW" if pcr_velocity < 0 else "WAIT"
                reentry_pe = "BLOCK"
            elif score <= -70:
                reentry_pe = "ALLOW" if pcr_velocity > 0 else "WAIT"
                reentry_ce = "BLOCK"

        return {
            "score": score,
            "direction": direction,
            "bias": direction,
            "confidence_bonus": confidence_bonus,
            "reason": reason,
            "snapshot_age": snapshot_age_seconds,
            "age_mode": age_mode,
            "quality": {
                "fresh": age_mode == "FULL",
                "complete": bool(analysis.get("support") and analysis.get("resistance")),
                "confidence": oc_quality_confidence
            },
            "trade_permission": {"CE": ce_state, "PE": pe_state},
            "reentry_permission": {"CE": reentry_ce, "PE": reentry_pe},
            "levels": {
                "primary_support": analysis.get("support"),
                "primary_resistance": analysis.get("resistance"),
                "secondary_support": analysis.get("support_secondary"),
                "secondary_resistance": analysis.get("resistance_secondary")
            }
        }

    def _get_default_payload(self) -> dict:
        return {
            "score": 0, "direction": "NEUTRAL", "confidence_bonus": 0,
            "reason": ["Fallback: Blank Analysis Passed"], "snapshot_age": 999, "age_mode": "IGNORE",
            "quality": {"fresh": False, "complete": False, "confidence": 0},
            "trade_permission": {"CE": "ALLOW", "PE": "ALLOW"},
            "reentry_permission": {"CE": "ALLOW", "PE": "ALLOW"},
            "levels": {"primary_support": None, "primary_resistance": None, "secondary_support": None, "secondary_resistance": None}
        }


if __name__ == "__main__":
    from pprint import pprint
    validator = OptionChainConfirmation()

    # 🧪 TEST 1: पुराना लेगेसी डेटा फॉर्मेट (Backward Compatibility Check)
    legacy_sample = {
        "pcr": 1.18,
        "support": 23900,
        "resistance": 24200
    }
    print("--- 🧪 TESTING LEGACY FORMAT ADAPTATION ---")
    pprint(validator.confirm(legacy_sample))

    # 🧪 TEST 2: नया इंस्टीट्यूशनल पेलोड फॉर्मेट (New Engine Check)
    modern_sample = {
        "timestamp": datetime.now(),
        "market_bias_score": 75,
        "pcr_velocity_5m": -0.04,  # High score + Negative velocity = Pullback Entry allowed
        "volume_pcr": 1.45,
        "strike_build_ups": {24000: {"ce_mode": "Short Build-up", "pe_mode": "Long Build-up"}},
        "support": 23900, "resistance": 24200,
        "support_secondary": 23800, "resistance_secondary": 24300
    }
    print("\n--- 🧪 TESTING MODERN INSTITUTIONAL PAYLOAD ---")
    pprint(validator.confirm(modern_sample))
