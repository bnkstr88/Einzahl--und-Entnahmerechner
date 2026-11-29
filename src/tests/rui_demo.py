# Oberflächentest der Beispielversion
import subprocess, sys
sys.exit(subprocess.run([sys.executable, 'tests/rui.py', 'rechner-beispiel.html']).returncode)
