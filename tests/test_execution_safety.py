import pytest
from ict_bot.execution.mt5 import MT5Adapter
from ict_bot.execution.paper import PaperBroker
def test_mt5_refuses_order():
    with pytest.raises(RuntimeError):MT5Adapter().submit({"side":"buy"})
def test_paper_rejection():
    assert PaperBroker(1).submit({})["status"]=="rejected"
