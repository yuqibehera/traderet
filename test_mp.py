import mediapipe as mp
print(f"File: {mp.__file__}")
print(f"Version: {getattr(mp, '__version__', 'unknown')}")
try:
    print(f"Solutions: {mp.solutions}")
except AttributeError as e:
    print(f"Error accessing solutions: {e}")
    print(f"Dir(mp): {dir(mp)}")
