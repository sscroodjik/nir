import unittest
from backtest import read, run, signal, ROOT, date, timedelta
from tempfile import TemporaryDirectory
from pathlib import Path

class Checks(unittest.TestCase):
    def setUp(self):
        self.data=[(date(2017,1,1)+timedelta(days=i),100.) for i in range(70)]
        self.args=(self.data,self.data[61][0],self.data[-1][0])

    def test_fee(self):
        s,c,t=run(*self.args,'Hold')
        self.assertAlmostEqual(s[5],10000*.999/1.001)
        self.assertEqual(len(t),2)
        self.assertEqual(c[-1][-1],0)

    def test_flat(self):
        self.assertEqual(run(*self.args,'SMA5/20')[0][5],10000)
        self.assertFalse(signal([1]*61,'Momentum30'))

    def test_drawdown(self):
        self.data[62]=(self.data[62][0],70.)
        self.assertAlmostEqual(run(*self.args,'Hold',0)[0][1],30)

    def test_lag(self):
        self.data[61]=(self.data[61][0],120.)
        for lag in (1,2):
            self.assertEqual(run(*self.args,'Momentum30',lag=lag)[2][0][0], self.data[61+lag][0])

    def test_future(self):
        a=run(*self.args,'SMA5/20')[1]
        self.data[66]=(self.data[66][0],200.)
        self.assertEqual(a[:6],run(*self.args,'SMA5/20')[1][:6])

    def test_bad_rows(self):
        with TemporaryDirectory() as d:
            f=Path(d)/'data.csv'
            for row in ['03,1','01,2','02,0','02,nan']:
                f.write_text('date,price\n2017-01-01,1\n2017-01-'+row)
                with self.assertRaises(ValueError):
                    read(f)

    def test_reference(self):
        d=read(ROOT/'eth.csv')
        self.assertEqual(len(d),791)
        s=run(d,date(2017,1,1),date(2018,12,31),'Hold')[0]
        self.assertAlmostEqual(s[5],10000*130.53/8.18*.999/1.001)
