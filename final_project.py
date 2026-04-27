import json
import requests
# API KEY

tickers = ["ADBE","AAPL","GOOG","HCA","HMC","NTDOY","RBLX","RIVN","TM","TSLA"]

def make_list(): #this function makes a list of the prices from the .txt files
    for line in lines:
        price = float(line.split(", ")[1])  # Split the line and extract the second element
        price = round(price, 2)
        prices.append(price)

def initial_data_pull(): #initially pulls all the data from the web API JSON
    key1 = "Time Series (Daily)" #Data I want in my CSV
    key2 = "4. close" #Data I want in my CSV
    for ticker in tickers: #Loops through each stock
        url = 'http://www.alphavantage.co/query?function=TIME_SERIES_DAILY&symbol=' + ticker + '&outputsize=full&apikey=API KEY' #Pulls up web API JSON for each stock
        request = requests.get(url) # Requests data from the url
        rqst_dictionary = json.loads(request.text) #Load JSON to make a python dictionary
        print(rqst_dictionary)
        file = open("/home/ubuntu/environment/final_project/data/" + ticker + ".csv", "w") #Creates new .csv file for each stock in write mode
        lines = [] #creates lines list
        for date in rqst_dictionary[key1]: #loops through each date (key) in the rqst_dictionary under the 1st key (Time Series (Daily))
            lines.append(date + ", " + rqst_dictionary[key1][date][key2] + "\n") #adds the date and the close price for each date on each line in the lines list
        lines = lines[::-1] #Restructures the list to be backwards (want the most recent dates on the bottom)
        file.writelines(lines) #Rewrites the .csv file
        file.close() #Closes the .csv file
        
def append_data(): #similar steps as def initial_data_pull
    key1 = "Time Series (Daily)"
    key2 = "4. close"
    for ticker in tickers:
        url = 'http://www.alphavantage.co/query?function=TIME_SERIES_DAILY&symbol=' + ticker + '&outputsize=full&apikey=API KEY'
        request = requests.get(url)
        rqst_dictionary = json.loads(request.text)
        csv_file = open("/home/ubuntu/environment/final_project/data/" + ticker + ".csv", "r") #creates new variable to open .csv file in read mode
        lines = csv_file.readlines() #reads the lines in the .csv file
        csv_file.close() #closes the .csv file
        latest_date = lines[-1].split(",")[0] #extracts the date (-1 last element, .split(",") splits at that, [0] starts at 1st value and goes until ",") from each line in the file (csv_file) and assigns it to the variable latest_date
        new_lines = [] #creates a list
        for date in rqst_dictionary[key1]:
            if date == latest_date: #if the current date is equal to the last date don't do anything
                break
            else:
                new_lines.append(date + ", " + rqst_dictionary[key1][date][key2] + "\n") #adds the new date and stock price to the respective list
        new_lines = new_lines[::-1]
        file = open("/home/ubuntu/environment/final_project/data/" + ticker + ".csv", "a") #opens file in append mode
        file.writelines(new_lines) #adds new line(s) to the .csv file
        file.close() #closes file
       
def meanReversionStrategy():
    TotalProfit = 0
    first_buy = 0
    buy = 0
    sell = 0
    i = 0
    for price in prices:
        if i > 4: #starts loop at day 5
            current_price = price #sets current price to price(i)
            average = (prices[i-1] + prices[i-2] + prices[i-3] + prices[i-4] + prices[i-5])/5 #5 day moving average
            if current_price < average * 0.96: #buy if price is lower than the average * .96
                if sell != 0: # If there's a previous sell, profit from short selling
                    TotalProfit += sell - current_price
                else:
                    buy = current_price
                if first_buy == 0:
                    first_buy = current_price #sets first buy to whatever the first price that satisfies the if statement
                if i == len(prices) - 1: #if i equals the list number of the last line in the prices list, it will prompt the below message
                    print("According to the mean reversion strategy, you should buy", ticker, "stock today.")
            elif current_price > average * 1.04 and buy != 0: #sells if price is greater than average *1.04 and buy doesn't equal 0
                if buy != 0: # If there's a previous buy, profit from short selling
                    TotalProfit += current_price - buy
                    buy = 0
                else:
                    sell = current_price
                if i == len(prices) - 1: #if i equals the list number of the last line in the prices list, it will prompt the below message
                    print("According to the mean reversion strategy, you should sell", ticker, "stock today.")
            else:
                if i == len(prices) - 1: #if i equals the list number of the last line in the prices list, it will prompt the below message
                    print("According to the mean reversion strategy, don't buy or sell", ticker, "today.")
                pass
        i += 1 #continues going through each list item by one
    PercentReturn = (TotalProfit)/(first_buy)*100 #returns percentage of returns
    return TotalProfit, PercentReturn #give called function these results

def simpleMovingAverageStrategy():
    TotalProfit = 0
    first_buy = 0
    buy = 0
    sell = 0
    i = 0
    for i in range(len(prices)-5): #makes sure it doesn't go past days that don't exist
        average = (prices[i] + prices[i+1] + prices[i+2] + prices[i+3] + prices[i+4])/5 #goes through 5 days, and i will iterate to find average for every 5 days
        current_price = prices[i+5] #sets current price to the day after the 5 day moving average
        if current_price > average: #buys if current price goes above average
            if sell != 0: # If there's a previous sell, profit from short selling
                TotalProfit += sell - current_price
            else:
                buy = current_price
            if first_buy == 0:
                first_buy = current_price #sets first buy to whatever the first price that satisfies the if statement
            if i == len(prices) - 6: #if i equals the list number of the last line in the prices list, it will prompt the below message
                print("According to the simple moving average strategy, you should buy", ticker, "stock today.")
        elif current_price < average: #sells if current price goes below average
            if buy != 0: # If there's a previous buy, profit from short selling
                TotalProfit += current_price - buy
                buy = 0
            else:
                sell = current_price
            if i == len(prices) - 6: #if i equals the list number of the last line in the prices list, it will prompt the below message
                print("According to the simple moving average strategy, you should sell", ticker, "stock today.")
        else:
            if i == len(prices) - 6: #if i equals the list number of the last line in the prices list, it will prompt the below message
                print("According to the simple moving average strategy, don't buy or sell", ticker, "today.")
            pass
    PercentReturn = (TotalProfit)/(first_buy)*100
    return TotalProfit, PercentReturn #give called function these results 

def bollingerBandsStrategy():
    TotalProfit = 0
    first_buy = 0
    buy = 0
    sell = 0
    i = 0
    for i in range(len(prices)-5): #makes sure it doesn't go past days that don't exist
        average = (prices[i] + prices[i+1] + prices[i+2] + prices[i+3] + prices[i+4])/5 #goes through 5 days, and i will iterate to find average for every 5 days
        current_price = prices[i+5] #sets current price to the day after the 5 day moving average
        if current_price > average * 1.05: #buys if current price goes above average * 1.05
            if sell != 0: # If there's a previous sell, profit from short selling
                TotalProfit += sell - current_price
            else:
                buy = current_price
            if first_buy == 0:
                first_buy = current_price #sets first buy to whatever the first price that satisfies the if statement
            if i == len(prices) - 6: #if i equals the list number of the last line in the prices list, it will prompt the below message
                print("According to the bollinger bands strategy, you should buy", ticker, "stock today.")
        elif current_price < average * .95: #sells if current price goes below average * .95
            if buy != 0: # If there's a previous buy, profit from short selling
                TotalProfit += current_price - buy
                buy = 0
            else:
                sell = current_price
            if i == len(prices) - 6: #if i equals the list number of the last line in the prices list, it will prompt the below message
                print("According to the bollinger bands strategy, you should sell", ticker, "stock today.")
        else:
            if i == len(prices) - 6: #if i equals the list number of the last line in the prices list, it will prompt the below message
                print("According to the bollinger bands strategy, don't buy or sell", ticker, "today.")
            pass
    PercentReturn = (TotalProfit)/(first_buy)*100
    return TotalProfit, PercentReturn #give called function these results 

def saveResults(): #function saves the results to the results.json file
    with open("/home/ubuntu/environment/final_project/results.json", "w" ) as trading_results:
        json.dump(results, trading_results, indent = 4) #puts results in there, indent = 4 makes the formatting better
        
results = {} #empty results dictionary
highest_profit = 0 #sets a variable to track highest profit
highest_ticker = str() #sets a string to track which stock is the best
best_strategy = str() #sets a string to track which strategy was the best

for ticker in tickers: #runs through each ticker (10 values in total or ticker = 0:9)
    initial_data_pull()
    append_data()
    file = open(f"/home/ubuntu/environment/final_project/data/{ticker}.csv", "r") #opens each .csv file and puts it in read mode
    lines = file.readlines() #reads each line of the file variable (which is the .txt file)
    prices = [] #creates list for the prices to go into
    make_list()
    results[f"{ticker}_prices"] = prices #stores the prices in the results dictionary with the respective <ticker>_alias
    mr_TotalProfit, mr_PercentReturn = meanReversionStrategy() #creates new variables that are associated with the respective returned values from the function
    results[f"{ticker}_mr_profit"] = mr_TotalProfit #stores the profit in the results dictionary with the respective <ticker>.alias
    results[f"{ticker}_mr_returns"] = mr_PercentReturn #stores the returns in the results dictionary with the respective <ticker>.alias
    sma_TotalProfit, sma_PercentReturn = simpleMovingAverageStrategy() #creates new variables that are associated with the respective returned values from the function
    results[f"{ticker}_sma_profit"] = sma_TotalProfit #stores the profit in the results dictionary with the respective <ticker>.alias
    results[f"{ticker}_sma_returns"] = sma_PercentReturn #stores the returns in the results dictionary with the respective <ticker>.alias
    bb_TotalProfit, bb_PercentReturn = bollingerBandsStrategy() #creates new variables that are associated with the respective returned values from the function
    results[f"{ticker}_bb_profit"] = bb_TotalProfit #stores the profit in the results dictionary with the respective <ticker>.alias
    results[f"{ticker}_bb_returns"] = bb_PercentReturn #stores the returns in the results dictionary with the respective <ticker>.alias
    if mr_TotalProfit > highest_profit: #tracks the mean reversion profit, and if it goes above its current value, it will change the profit, ticker, and best strategy
        highest_profit = mr_TotalProfit
        highest_ticker = ticker
        best_strategy = "Mean Reversion Strategy" 
    if sma_TotalProfit > highest_profit: #tracks the simple moving average profit, and if it goes above its current value, it will change the profit, ticker, and best strategy
        highest_profit = sma_TotalProfit
        highest_ticker = ticker
        best_strategy = "Simple Moving Average Strategy"
    if bb_TotalProfit > highest_profit: #tracks the bollinger bands profit, and if it goes above its current value, it will change the profit, ticker, and best strategy
        highest_profit = bb_TotalProfit
        highest_ticker = ticker
        best_strategy = "Bollinger Bands Strategy"
results["best_strategy"] = best_strategy #Stores results in results dictionary
results["highest_profit"] = highest_profit #Stores results in results dictionary
results["highest_ticker"] = highest_ticker #Stores results in results dictionary
saveResults() #calls function to store data from results{} in results.json file
print("Highest Profit Srategy:", best_strategy, "\nTicker:", highest_ticker, "\nHighest Profit:", highest_profit) #Prints highest values to console

#Could not figure out how to connect the paper trading account with my code. I know
#I would like some guidence on how to set that up. I am aware I don't have it for final
#grading, but I would like to know how to do it for future reference. Thanks!