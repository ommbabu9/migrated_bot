from option_bot.structure.structure_engine import StructureEngine

def log(*args, **kwargs):
    pass

engine = StructureEngine(log)

print("===================================")
print("STRUCTURE ENGINE READY")
print("===================================")

state = engine.update({
    "time": "TEST",
    "open": 100,
    "high": 101,
    "low": 99,
    "close": 100.5,
})

print("Keys:", sorted(state.keys()))
print("Trend:", state.get("trend"))
print("Liquidity:", state.get("liquidity"))
print("Liquidity Direction:", state.get("liquidity_direction"))
