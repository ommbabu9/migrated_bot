# option_bot/engine/engine_switcher.py
# FINAL CLEAN ARCHITECTURE
# Entry Time-Controlled | Exit via GlobalPositionManager
# Jai Jagannath 🙏

class EngineSwitcher:

    def __init__(self, logger, engines):
        self.log = logger
        self.engines = engines
        self.active_name = None

    def _find_engine(self, candle_time):
        t = candle_time.time()
        for e in self.engines:
            if e["start"] <= t < e["end"]:
                return e
        return None

    def on_candle(self, candle):

        now = candle["time"]
        engine_cfg = self._find_engine(now)

        if engine_cfg:

            name = engine_cfg["name"]
            engine = engine_cfg["engine"]

            if self.active_name != name:
                if self.active_name:
                    self.log("POWER", f"❌ {self.active_name} OFF")

                self.active_name = name
                self.log("POWER", f"✅ {name} ON")

                if hasattr(engine, "reset_day"):
                    engine.reset_day()

            engine.on_candle(candle)

        else:
            if self.active_name is not None:
                self.log("POWER", f"❌ {self.active_name} OFF")
                self.active_name = None
