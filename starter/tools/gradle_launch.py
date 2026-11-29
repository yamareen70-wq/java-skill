import sys,subprocess
from pathlib import Path
from toolchain import command
P=Path(__file__).resolve().parents[1]
if __name__=='__main__':sys.exit(subprocess.call(command(P)+sys.argv[1:],cwd=P))
