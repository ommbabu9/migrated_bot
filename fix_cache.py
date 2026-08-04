import shutil
import re
import os
import time

print("=" * 60)
print("🔧 CACHE FIX FOR option_chain_observer.py")
print("=" * 60)

# Step 1: Backup
print("\n📁 Step 1: Creating backup...")
shutil.copy(
    "option_bot/ai_ml/option_chain_observer.py",
    "option_bot/ai_ml/option_chain_observer.py.bak"
)
print("✅ Backup created: option_chain_observer.py.bak")

# Step 2: Read file
print("\n🔧 Step 2: Applying fix...")
with open("option_bot/ai_ml/option_chain_observer.py", "r") as f:
    content = f.read()

# Step 3: Replace
old_code = '''        try:
            cache = getattr(shared_state, "live_option_cache", {})'''

new_code = '''        try:
            # Try to load from JSON cache first
            from option_bot.runtime.shared_cache.cache_io import load_cache
            cache = load_cache()
            
            # Fallback to shared_state if JSON cache is empty
            if not cache:
                cache = getattr(shared_state, "live_option_cache", {})'''

content = content.replace(old_code, new_code)

# Step 4: Save
with open("option_bot/ai_ml/option_chain_observer.py", "w") as f:
    f.write(content)

print("✅ Fix applied successfully!")

# Step 5: Verify
print("\n✅ Step 3: Verifying...")
if "load_cache" in content:
    print("✅ load_cache() found in file!")
else:
    print("❌ ERROR: load_cache() NOT found!")

# Step 6: Test load_cache
print("\n🧪 Step 4: Testing load_cache()...")
try:
    from option_bot.runtime.shared_cache.cache_io import load_cache
    c = load_cache()
    print(f"✅ load_cache() works! Keys: {len(c)}")
    print(f"Keys: {list(c.keys())}")
except Exception as e:
    print(f"❌ Test failed: {e}")

print("\n" + "=" * 60)
print("✅ FIX COMPLETE!")
print("=" * 60)
