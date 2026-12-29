import unittest,struct
from organ_codec import encode,decode
class Test(unittest.TestCase):
    def fixture(self):
        v=[(float(i),0.,0.) for i in range(6)]
        f=[(0,1,2),(3,4,5)]
        m=[0,1];s=[False,True];blocks=[(0,3,1),(3,3,1)]
        return v,f,m,s,blocks
    def test_roundtrip(self):
        v,f,m,s,b=self.fixture()
        p,stats=encode(v,f,m,s,b)
        self.assertEqual(stats["templates"],1);self.assertEqual(decode(p),(v,f,m,s,None))
    def test_no_cross_organ(self):
        v,f,m,s,b=self.fixture();f[1]=(1,4,5)
        with self.assertRaises(ValueError):encode(v,f,m,s,b)
    def test_missing_organ(self):
        v,f,m,s,b=self.fixture()
        with self.assertRaises(ValueError):encode(v,f,m,s,b[:1])
    def test_truncation_and_trailing(self):
        v,f,m,s,b=self.fixture();p,_=encode(v,f,m,s,b)
        for i in range(len(p)):
            with self.assertRaises(ValueError):decode(p[:i])
        with self.assertRaises(ValueError):decode(p+b"x")
    def test_color_roundtrip(self):
        v,f,m,s,b=self.fixture();colors=[(.25,.5,.75,1.)]*6
        p,_=encode(v,f,m,s,b,colors=colors)
        self.assertEqual(decode(p),(v,f,m,s,colors))
        with self.assertRaises(ValueError):encode(v,f,m,s,b,colors=colors[:-1])
    def test_bad_reference(self):
        v,f,m,s,b=self.fixture();p,_=encode(v,f,m,s,b);p=bytearray(p)
        # header 22 bytes, template 8+13 bytes; first reference next.
        struct.pack_into("<H",p,44,7)
        with self.assertRaises(ValueError):decode(p)
if __name__=="__main__":unittest.main()
