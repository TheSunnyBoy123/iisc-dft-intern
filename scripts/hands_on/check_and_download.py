#!/usr/bin/env python3
"""
Check status and generate plots when you wake up.
Run this when you reconnect to check all tutorials.
"""

import subprocess
import os

def ssh(cmd):
    return subprocess.run(
        f'sshpass -p \'sun@2026\' ssh -o "BindAddress=10.10.10.13" -o StrictHostKeyChecking=no sunrajp23@172.31.1.84 "{cmd}"',
        shell=True, capture_output=True, text=True
    ).stdout.strip()

def check_all():
    print("=" * 60)
    print("CHECKING ALL TUTORIAL STATUS")
    print("=" * 60)

    # Smearing
    smearing_total = int(ssh("ls QE-SSP/gr/smearing/*.out 2>/dev/null | wc -l") or 0)
    smearing_completed = 0
    for sf in ['fd', 'gauss', 'mp', 'mv']:
        for se in [0.005, 0.010, 0.015, 0.020, 0.025, 0.030, 0.035, 0.040]:
            if ssh(f'grep -q "JOB DONE" QE-SSP/gr/smearing/{sf}.{se:.3f}.out 2>/dev/null && echo 1') == '1':
                smearing_completed += 1
    print(f"Smearing: {smearing_completed}/32 completed")

    # PPS
    pps_total = int(ssh("ls QE-SSP/gr/pps/*.out 2>/dev/null | wc -l") or 0)
    print(f"PPS: {pps_total}/6 completed")

    # Relax
    relax_done = "done" in ssh("grep 'JOB DONE' QE-SSP/gr/relax/relax.out 2>/dev/null")
    relax_iter = ssh("grep -c 'iteration' QE-SSP/gr/relax/relax.out 2>/dev/null")
    print(f"Relax: {'DONE' if relax_done else f'{relax_iter} iterations'}")
    if relax_done:
        # Extract final positions
        result = ssh("grep -A3 'Begin final coordinates' QE-SSP/gr/relax/relax.out 2>/dev/null | head -5")
        print(result)

    # VC-Relax
    vcrelax_done = "done" in ssh("grep 'JOB DONE' QE-SSP/gr/vc-relax/vc-relax.out 2>/dev/null")
    vcrelax_iter = ssh("grep -c 'iteration' QE-SSP/gr/vc-relax/vc-relax.out 2>/dev/null")
    print(f"VC-Relax: {'DONE' if vcrelax_done else f'{vcrelax_iter} iterations'}")

    print()

    # Extract smearing data
    if smearing_completed > 0:
        print("Extracting smearing data...")
        ssh("cd QE-SSP/gr/smearing && python3 << 'EOF'\nresults = []\nfor sf in ['fd', 'gauss', 'mp', 'mv']:\n    for se in [0.005, 0.010, 0.015, 0.020, 0.025, 0.030, 0.035, 0.040]:\n        fname = f'{sf}.{se:.3f}.out'\n        try:\n            with open(fname) as f:\n                c = f.read()\n                if 'JOB DONE' in c:\n                    for l in c.split('\\n'):\n                        if l.strip().startswith('!'):\n                            e = l.split('=')[1].split()[0]\n                            results.append(f'{sf} {se} {e}')\n        except: pass\nwith open('calc-smearing.dat','w') as f:\n    f.write('\\n'.join(results)+'\\n')\nprint(f'Extracted {len(results)} results')\nEOF")

    # Download data files
    print("\nDownloading data files...")
    subprocess.run(f'sshpass -p \'sun@2026\' scp -o "BindAddress=10.10.10.13" -o StrictHostKeyChecking=no sunrajp23@172.31.1.84:QE-SSP/gr/smearing/calc-smearing.dat /Users/sunraj/Desktop/college/summer\\ intern/', shell=True)
    print("Done!")

if __name__ == '__main__':
    check_all()
