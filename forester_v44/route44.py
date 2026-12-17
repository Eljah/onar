from testseat import *
pitchEnd=edge(6.5,27.5)
def route(i):
 if i<=130:return path(i/130)
 t=(i-130)/50
 return state(6.5,2.3+(pitchEnd-2.3)*t,27.4+.1*t,1.35)
