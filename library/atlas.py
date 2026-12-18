"""V2.2 asset verification; legacy rendering atlas is retired. No generation of old images."""
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from visual_v22.check import verify
if __name__=="__main__":
    verify()
    print("No legacy atlas regeneration. Add reviewed V2.2 files and update manifest.")
