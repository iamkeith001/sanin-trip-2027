from pathlib import Path
import sys
folder=Path(__file__).parent
for file in (['rail','camera'] if '--test' in sys.argv else ['rail','cards','camera']):exec((folder/(file+'.py')).read_text())
