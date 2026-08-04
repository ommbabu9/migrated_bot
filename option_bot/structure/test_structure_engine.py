from option_bot.structure.structure_engine import StructureEngine

def log(tag, msg):
    print(f"[{tag}] {msg}")

engine = StructureEngine(log)

candles = [
    {"time":"09:15","open":100,"high":101,"low":99,"close":100},
    {"time":"09:16","open":100,"high":103,"low":100,"close":102},
    {"time":"09:17","open":102,"high":106,"low":101,"close":105},
    {"time":"09:18","open":105,"high":104,"low":102,"close":103},
    {"time":"09:19","open":103,"high":102,"low":100,"close":101},
    {"time":"09:20","open":101,"high":103,"low":99,"close":102},
    {"time":"09:21","open":102,"high":104,"low":101,"close":103},
    {"time":"09:22","open":103,"high":108,"low":102,"close":107},
    {"time":"09:23","open":107,"high":105,"low":103,"close":104},
    {"time":"09:24","open":104,"high":103,"low":101,"close":102},
]

for i, candle in enumerate(candles, start=1):
    result = engine.update(candle)
    print(f"\n=== Candle {i} ({candle['time']}) ===")
    print(result)

extra = [
    {"time":"09:25","open":102,"high":102,"low":98,"close":99},
    {"time":"09:26","open":99,"high":101,"low":97,"close":100},
    {"time":"09:27","open":100,"high":103,"low":99,"close":102},
]

for candle in extra:
    result = engine.update(candle)
    print(f"\n=== Candle {candle['time']} ===")
    print(result)
