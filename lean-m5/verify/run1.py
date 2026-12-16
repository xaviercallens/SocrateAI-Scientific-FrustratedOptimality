import sys; sys.path.insert(0,'/mnt/data/xdev-cache/lean-m5/verify/tools')
import vrun
sys.exit(vrun.compile(vrun.V+'/check',sys.argv[1]))
