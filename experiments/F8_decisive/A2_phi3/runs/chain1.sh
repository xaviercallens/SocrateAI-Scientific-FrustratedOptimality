cd /home/xavkal/SocrateAI-Scientific-FrustratedOptimality/experiments/F8_decisive/A2_phi3
P=/mnt/data/xdev-cache/venv-arb/bin/python
for n in h2e_ctl_fault_2e-4_t6.9e-4 h2e_ctl_neg_6.9e-4; do taskset -c 2,3 $P -I cert2.py runs/$n.json runs/${n}_out.json > runs/$n.log 2>&1; done
taskset -c 2,3 $P -I cert2.py runs/h2e_g_6.8e-4.json runs/h2e_g_6.8e-4_out.json > runs/h2e_g_6.8e-4.log 2>&1
