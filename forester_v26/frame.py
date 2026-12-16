from energy import *
from pack import boxes
from itertools import product
def corners(b):
 return np.array(b[2:5])+np.array(list(product([-1,1],repeat=3)))*np.array(b[5:])/2
