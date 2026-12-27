import pandas as pd
import pytest
from download_data import validate

def sample():
    return pd.DataFrame({'Open':[100,101], 'High':[103,104], 'Low':[99,100], 'Close':[102,103], 'Volume':[1000,1100]}, index=pd.to_datetime(['2024-01-01','2024-01-02']))

def test_valid():
    validate(sample())

def test_invalid_bounds():
    x=sample(); x.iloc[0,x.columns.get_loc('High')]=90
    with pytest.raises(ValueError): validate(x)

def test_duplicate_date():
    x=sample(); x.index=[x.index[0],x.index[0]]
    with pytest.raises(ValueError): validate(x)
