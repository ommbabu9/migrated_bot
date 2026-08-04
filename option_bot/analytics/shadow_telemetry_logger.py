# 📊 AUTOMATED SHADOW FIELD RECORDER FOR POST-MARKET REGRESSION
import json
import logging
import os
from datetime import datetime

class ShadowTelemetryLogger:
    def __init__(self, log_dir="logs"):
        if not os.path.exists(log_dir):
            os.makedirs(log_dir)
        
        self.filepath = os.path.join(log_dir, f"shadow_analysis_{datetime.now().strftime('%Y%m%d')}.jsonl")
        
        # Initialize internal logger safely
        self.logger = logging.getLogger("ShadowTelemetry")
        self.logger.setLevel(logging.INFO)
        if not self.logger.handlers:
            handler = logging.FileHandler(self.filepath)
            handler.setFormatter(logging.Formatter('%(message)s'))
            self.logger.addHandler(handler)

    def record_snapshot(self, nifty_spot, analyzer_payload):
        """Logs the snapshot matrix cleanly into JSONL format."""
        try:
            log_item = {
                "timestamp": datetime.now().isoformat(),
                "nifty_spot": nifty_spot,
                "pcr": analyzer_payload.get("pcr"),
                "volume_pcr": analyzer_payload.get("volume_pcr"),
                "pcr_velocity": analyzer_payload.get("pcr_velocity_5m"),
                "market_bias_score": analyzer_payload.get("market_bias_score"),
                "resistance": analyzer_payload.get("resistance"),
                "support": analyzer_payload.get("support")
            }
            self.logger.info(json.dumps(log_item))
        except Exception as e:
            print(f"Shadow logger write failure: {str(e)}")
