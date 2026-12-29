"""Stable identifiers; patch semantics independent of Blender."""
def descendants(records, cut):
    if cut not in records or records[cut][0] < 0: raise ValueError("not a removable branch")
    out={cut}
    for i in sorted(records):
        if records[i][0] in out: out.add(i)
    return out

def reference(records, cut):
    out=set()
    for i in records:
        j=i
        while j>=0:
            if j==cut: out.add(i); break
            j=records[j][0]
    return out

def transaction(records, cut, inserted, ceiling):
    gone=descendants(records,cut)
    assert gone==reference(records,cut)
    if records[cut][2] not in (1,2,3,4): raise ValueError("protected organ")
    staged={i:v for i,v in records.items() if i not in gone}
    for i,v in sorted(inserted.items()):
        if i<ceiling or i in staged or v[0] not in staged or v[0]>=i or not 0<=v[1]<staged[v[0]][3]:
            raise ValueError("bad new organ or socket")
        staged[i]=v
    return staged,gone
