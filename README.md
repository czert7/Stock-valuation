# Stock evaluation using yfinance
#### Video Demo: https://www.youtube.com/watch?v=DH7pXLv34d4
#### Desription:
Program implemented in the project serves for stock price evaluation based on two different methods - Graham valuation and the Discounted Cash Flow model (DCF) valuation.\
Based on the user-inputted ticker symbol of the stock, the program valuates the price of the stock using the Graham and DCF methods. The program then compares the valuated stock prices to the current price of the stock on the market and outputs whether the price of the stock is either overvalued or undervalued - the valuated stock price is higher/lower than the market stock price.
\
\
Program utilizes the library *yfinance*, which uses Yahoo Finance's public APIs to access stock exchange market data. *yfinance* is built around Ticker objects which fetch market data of the corresponding ticker symbol. Stored data in the Ticker object is designed to be returned as a Pandas DataFrame or data series format. This fact had to be considered when testing the project with pytest asserts.
\
\
Another library used is *fredapi*, needed for the Graham valuation method to get Moody's AAA corporate bond yield from the Federal Reserve Economic Data (FRED) database. *fredapi* uses an API key for the FRED website. The FRED API limits one key to 120 requests per minute, which is very unlikely to be exceeded even if the program would be used by more than one user, as the only data from the FRED API is the AAA corporate bond yield. That is why the API key is stored directly in the program as the variable API_KEY.
\
\
Libraries *yfinance* and *fredapi* are the requirements for the program. No other libraries need to be installed, as *yfinance* automatically installs other libraries it is built on, such as pandas.
\
\
Function *create_ticker* is used for creating the ticker object based on the ticker symbol which the user has inputted in the terminal. User input is checked for the use of lowercase instead of uppercase letters for the ticker symbol and blank spaces. *yfinance* doesn't raise a ValueError for non-existing tickers or non-supported stock exchange tickers and instead creates an empty object. A ValueError is raised by checking if the historic data of the ticker object is empty.\
\
Graham valuation is based on Earnings per Share (EPS) multiplied by the expected growth rate of the company and divided by the AAA yield. As already mentioned, the AAA yield is retrieved from the *fredapi* library, which is done in the *AAA_yield* function. Earnings per share are calculated using the *calc_eps* function. calc_eps returns historic EPS for the last four years by dividing the net income of the stock's representative company by shares outstanding which are available on the market. The growth rate is estimated as the Compound Annual Growth Rate (CAGR) based on the historic EPS for the time period which is available in *yfinance* - 4 years. \
\
For better use in the main *graham* function, CAGR is returned as a number rather than a percentage from the *CAGR* function. Function *graham* then calculates the Graham valuation. The Graham value is printed and compared to the latest stock price available in *yfinance* in the *main()* function.
\
\
DCF valuation is based on the present value (discounted) of future free cash flow (FFCF) of the analyzed company. FFCF is calculated in the *calc_ffcf* function. FFCF is forecasted for 5 years based on free cash flow market data available in *yfinance*. Average free cash flow is calculated from the sum of free cash flow increases between the following years; FCF increases are expressed in percentages. As *yfinance* is limited to a four-year historic period, a boundary average FCF for rapidly growing stocks was set. Otherwise, FFCF for rapidly growing companies in recent years would be forecasted far too highly, which wouldn't take into account longer time periods and these rapidly growing companies would always be valued as undervalued. \
\
FFCF is then discounted to get the present value of FFCF. The discount rate was chosen as the inflation-adjusted growth rate of the S&P index - 6.5% in the *dcf_value* function. The terminal value (estimated value at the end of the projection period) is added to the sum of discounted FFCF. The growth rate for the terminal value was chosen as the average GDP increase of 2.5%, and the discount rate remained the same as before (6.5%).\
\
To get the total value available for shareholders of the company (equity value), cash & cash equivalents were added to the sum of DCF and total debt was subtracted; both values are available in *yfinance*'s balance sheet. Equity value is then divided by shares outstanding to get the final DCF value, which is returned from *dcf_value*. As with the Graham value, the DCF value is printed and compared to the latest stock price in the *main()* function.

