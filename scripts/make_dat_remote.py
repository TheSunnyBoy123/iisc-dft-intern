import subprocess, os

base = '/scratch/sunraj/MnN/elastic'

out = subprocess.run('grep "^!.*total" ' + base + '/unstrained.out', shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
E0 = float(out.stdout.decode().split()[-2])
print('E0 = %.8f' % E0)

modes = ['ortho', 'tetra', 'axial_a', 'axial_c', 'shear_xy', 'shear_yz']
deltas = ['+0.010', '+0.005', '-0.005', '-0.010']

for mode in modes:
    rows = [(0.0, E0)]
    for d in deltas:
        fname = base + '/' + mode + '_' + d + '.out'
        if not os.path.exists(fname):
            print('WARNING: ' + fname + ' not found')
            continue
        out = subprocess.run('grep "^!.*total" ' + fname, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        if not out.stdout.decode().strip():
            print('WARNING: no energy in ' + fname)
            continue
        E = float(out.stdout.decode().split()[-2])
        rows.append((float(d), E))
    
    rows.sort(key=lambda x: x[0])
    
    dat = base + '/' + mode + '.dat'
    with open(dat, 'w') as f:
        f.write('# delta Energy(Ry)\n')
        for d, E in rows:
            f.write('%+.3f %.8f\n' % (d, E))
    
    print(mode + '.dat: ' + str(len(rows)) + ' entries')
    with open(dat) as f:
        print(f.read().strip())
    print('---')
