"""Start the 3 independent 5 s clips, with one receipt per unique shot."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys,subprocess
root=Path(__file__).parent
def launch(name):
    subprocess.run([sys.executable,'-B',str(root/'motion.py'),'E:/CodexMedia/Projects/AI2027',name,*sys.argv[1:]],check=True)
if __name__=='__main__':
    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(launch,['world','lab','robots']))
