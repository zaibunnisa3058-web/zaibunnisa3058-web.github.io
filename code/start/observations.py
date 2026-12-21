"""Bundle the original upper half mesh and cell velocities at the nine comparison times."""
from analyse import geometry,field,ROOT,LAB,np
d=ROOT/'a41'
nodes,quads,centres,x,idx=geometry(d)
np.savez_compressed('observations.npz',nodes=nodes,quads=quads,centres=centres,axis_x=x,axis_cells=idx,times=LAB[:,0],
                    velocity=np.array([field(d/f'{t:g}') for t in LAB[:,0]]))
