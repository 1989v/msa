import sys,os; sys.path.insert(0,'.')
import numpy as np, gwangjang as G
for n in ('k_cond','k_bowls','k_plates','k_cups','k_tissue','k_sign','k_board','k_foil','k_sauce','k_pans','c_pots','c_oil','c_boxes','c_basins','c_cooker','c_bundle','f_steel','f_print','f_menu','f_cloth','f_sheet','f_open','h_fan','h_hood','h_wires','h_bags','h_menu','h_strip','u_gas','sp_0','sp_1','w_packs'):
    m=G.kit(n,np.random.default_rng(1)); V=np.concatenate(m.v); print(n,len(m.f),V.min(0).round(2).tolist(),V.max(0).round(2).tolist())
for v in range(6): print(v,len(G.counter(v,1).f),len(G.counter(v,0).f))
