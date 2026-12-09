import json, sys, numpy as np
useky=json.loads(sys.argv[1])
for n in sys.argv[2:]:
    R=json.load(open(f"srovnani/{n}_metriky.json"))
    print(n.ljust(14), "  ".join(f"{nm}: SSIMt {np.mean([r['ssim_text'] for r in R[a:b]]):.3f} IoU {np.mean([r['iou'] for r in R[a:b]]):.3f}" for nm,(a,b) in useky.items()))
