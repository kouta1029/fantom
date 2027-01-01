CUTS=[(0,144),(144,360),(360,528),(528,698)]
def keys():
    r=[]
    for a,b in CUTS: r+=sorted(set(list(range(a,b,4))+[b-1]))
    return r
