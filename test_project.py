import pytest
import yfinance as yf
from project import create_ticker
from project import calc_eps
from project import graham
from project import calc_ffcf
from project import dcf_value
import pandas
import numpy

def test_create_ticker():
    assert isinstance(create_ticker("MSFT"), yf.Ticker)
    with pytest.raises(ValueError) as excinfo:
        create_ticker("watermelon")
    assert str(excinfo.value) == "Invalid symbol"


def test_calc_eps():
    assert isinstance(calc_eps(yf.Ticker("MSFT")), pandas.core.series.Series)

def test_graham():
    assert isinstance(graham(calc_eps(create_ticker("MSFT"))), numpy.float64)

def test_dcf_value():
    assert isinstance(dcf_value(create_ticker("MSFT"), calc_ffcf(create_ticker("MSFT"))), numpy.float64)

