"""Uniform perpendicular crossing, front enters to final tail clearing."""
def seconds(count, length, gap, width, kmh):
    if type(count) is not int or count<1 or min(length,width,kmh)<=0 or gap<0:
        raise ValueError("invalid crossing")
    return (width+count*length+(count-1)*gap)*3.6/kmh

if __name__=="__main__":
    assert seconds(1,20,5,12,3)==38.4
    assert abs(seconds(10,20,5,12,3)-308.4)<1e-6
    assert abs(seconds(39,20,5,12,3)-1178.4)<1e-6
    assert abs(seconds(40,20,5,12,3)-1208.4)<1e-6
    for v in [2.66,3,4.21]:
        print(v,seconds(40,20,5,12,v)/60)
