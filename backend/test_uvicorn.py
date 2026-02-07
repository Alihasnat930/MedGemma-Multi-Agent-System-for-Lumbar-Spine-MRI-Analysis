import uvicorn
import sys

print(f"Python: {sys.version}")
print(f"Uvicorn version: {uvicorn.__version__}")

try:
    print("Attempting to import main...")
    import main
    print("Main imported successfully!")
    print(f"App: {main.app}")
    
    print("\nStarting uvicorn...")
    uvicorn.run(main.app, host="0.0.0.0", port=8001, log_level="debug")
except Exception as e:
    print(f"Error: {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()
