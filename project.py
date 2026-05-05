import yfinance as yf
from fredapi import Fred


API_KEY = '92c40d48926aaff72d08db0f3a788174'

#Create a ticker object from the symbol of the stock
def create_ticker(symbol):
    symbol = symbol.upper().strip()

    #yfinance does not raise Error for non-existing symbols, only makes empty object - Error check for non-existing/non-supported symbols
    history_data = yf.Ticker(symbol).history(period = "1y")
    if history_data.empty:
        raise ValueError("Invalid symbol")

    ticker_obj = yf.Ticker(symbol)
    return ticker_obj

def calc_eps(ticker):
    income = ticker.get_income_stmt(freq="yearly")
    net_income = income.loc["NetIncome"]
    net_income = net_income.dropna()
    ticker_info = ticker.get_info()
    shares = ticker_info.get("sharesOutstanding")
    eps_historical = net_income/shares
    return eps_historical


def CAGR(EV, BV, n):
    rate = (EV/BV)**(1/n) - 1
    return rate

def AAA_yield():
    fred = Fred(api_key='92c40d48926aaff72d08db0f3a788174')
    aaa_yield = fred.get_series('AAA')
    Y = aaa_yield.iloc[-1]
    return Y

def graham(eps_historical):
    end_eps = eps_historical.iloc[0]
    beg_eps = eps_historical.iloc[-1]
    period = len(eps_historical)-1

    growth_rate = CAGR(end_eps, beg_eps, period)
    #Growth rate is in percentage
    g = growth_rate*100

    Y = AAA_yield()

    V = end_eps*(8.5 + 2*g)*4.4/Y
    return V

def calc_ffcf(ticker):
    cashflow = ticker.get_cash_flow(freq="yearly")
    fcf = cashflow.loc["FreeCashFlow"].dropna()
    fcf_growth = []
    for i in range(len(fcf)-1):
        x = (fcf.iloc[i]/fcf.iloc[i+1] - 1)*100
        fcf_growth.append(x)

    #Boundary for rapidly growing stocks
    fcf_growthAvg = sum(fcf_growth)/len(fcf_growth)
    if fcf_growthAvg > 30:
        fcf_growthAvg = 25
    fcf_latest = fcf.iloc[0]
    future_fcf = []

    #Forecast period to generate future free cash flow - default 5 years
    forecast_period = 4

    for i in range(forecast_period):
        future_fcf.append(fcf_latest*(1+fcf_growthAvg/100))
        fcf_latest = fcf_latest*(1+fcf_growthAvg/100)
    return future_fcf

def dcf_value(ticker, ffcf):
    # Perpetual growth rate estimated as GDP growth rate (slighy higher) - 2 %; discount rate seen as inflation adjusted growth rate of S&P index - 6.5 %
    perp_g = 2
    d = 6.5
    #Calculate present value of future free cash flow - discounted ffcf
    pv_ffcf = []
    for i in range(len(ffcf)):
        t = i + 1
        x = ffcf[i]/((1+d/100)**t)
        pv_ffcf.append(x)

    #Terminal value
    TV_ffcf = pv_ffcf[-1]*(1+perp_g/100)/(d/100-perp_g/100)
    pv_ffcf.append(TV_ffcf)

    sum_dffcf = sum(pv_ffcf)

    #Cash & cash equivalents and total debt
    balance_sheet = ticker.get_balance_sheet(freq="yearly")
    CCeq = balance_sheet.loc["CashAndCashEquivalents"]
    CCeq = CCeq.iloc[0]
    total_debt = balance_sheet.loc["TotalDebt"]
    total_debt = total_debt.iloc[0]

    #Equity value
    equity_value = sum_dffcf + CCeq - total_debt
    stock_info = ticker.get_info()
    shares = stock_info.get("sharesOutstanding")

    dcf_value = equity_value/shares
    return dcf_value

def main():
    symbol = input("What stock do you want to valuate? Please write the ticker symbol of the stock: ")

    stock = create_ticker(symbol)



    stock_price = stock.history(period="1d", interval="1d")
    stock_price = stock_price['Close'].iloc[-1]

    print(f"Current price of stock is {stock_price.round(2)} $ \n")

    eps = calc_eps(stock)

    GrahamValuation = graham(eps)
    print(f"Graham valuation of the stock {symbol.upper().strip()} is {GrahamValuation.round(2)} $")

    if GrahamValuation > stock_price:
        print(f"Based on Graham valuation {symbol.upper().strip()} stock price is undervalued \n")
    else:
        print(f"Based on Graham valuation {symbol.upper().strip()} stock price is overvalued \n")

    ffcf = calc_ffcf(stock)
    dcfValuation = dcf_value(stock, ffcf)

    print(f"Discounted cash flow valuation of the stock {symbol.upper().strip()} is {dcfValuation.round(2)}")
    if dcfValuation > stock_price:
        print(f"Based on discounted cash flow valuation {symbol.upper().strip()} stock price is undervalued \n")
    else:
        print(f"Based on discounted cash flow valuation {symbol.upper().strip()} stock price is overvalued \n")




if __name__ == "__main__":
    main()




