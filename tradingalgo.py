def apply_weekly_buy_monday_sell_friday_strategy(df, target_vol=0.10):
    df['Return'] = df['Close'].pct_change()
    df['Volatility'] = df['Return'].rolling(20).std()*np.sqrt(252)
    df['Weekday'] = df.index.dayofweek
    df['MA_Short'] = df['Close'].rolling(window=10).mean()
    df['MA_Long'] = df['Close'].rolling(window=50).mean()
    #making signal
    df['Forecast']= 0
    df['Position']= 0
    in_position = False
    for i in range(1,len(df)):
        weekday = df.iloc[i]['Weekday']
        if weekday == 0 and in_position is False:
            df.iat[i, df.columns.get_loc('Forecast')]=10
            df.iat[i, df.columns.get_loc('Position')]=1
            in_position = True
        elif weekday==4 and in_position:
            df.iat[i, df.columns.get_loc('Forecast')]=-10
            df.iat[i, df.columns.get_loc('Position')]=0
            in_position = False
        else:
            df.iat[i, df.columns.get_loc('Forecast')] = 0
            df.iat[i, df.columns.get_loc('Position')] = df.iat[i - 1, df.columns.get_loc('Position')]
    # Position sizing fixed at entry
    df["PositionSize"] = 0.0
    size = 0.0
    in_position = False
    for i in range(1, len(df)):
        f = df.iloc[i]["Forecast"]
        vol = df.iloc[i]["Volatility"]
        if not in_position and f == 10:
            # size = min(target_vol / vol, 1.0)
            size = 1
            df.iat[i, df.columns.get_loc("PositionSize")] = size
            in_position = True
        elif in_position and f == -10:
            size = 0.0
            df.iat[i, df.columns.get_loc("PositionSize")] = 0.0
            in_position = False
        else:
            df.iat[i, df.columns.get_loc("PositionSize")] = size

    # Strategy performance
    df["StrategyReturn"] = df["PositionSize"].shift(1) * df["Return"]
    df["Equity"] = (1 + df["StrategyReturn"]).cumprod()
    df["BuyHoldEquity"] = (1 + df["Return"]).cumprod()

    return df


def three_day_pullback(df,rsi_period=14, target_vol=0.10):
    df['Return'] = df['Close'].pct_change()
    df['Volatility'] = df['Return'].rolling(20).std()*np.sqrt(252)
    df['Weekday'] = df.index.dayofweek
    df['MA_Short'] = df['Close'].rolling(window=10).mean()
    df['MA_Long'] = df['Close'].rolling(window=50).mean()
    # RSI Calculation
    delta = df["Close"].diff()
    gain = delta.where(delta > 0, 0)
    loss = -delta.where(delta < 0, 0)
    avg_gain = gain.rolling(window=rsi_period).mean()
    avg_loss = loss.rolling(window=rsi_period).mean()
    rs = avg_gain / avg_loss
    df["RSI"] = 100 - (100 / (1 + rs))
    #making signal
    df['Forecast']= 0
    df['Position']= 0
    df['HoldingDay'] = 0
    in_position = False
    for i in range(2,len(df)):
        current_day_return = df.iloc[i]['Return']
        _1d_previous_return = df.iloc[i-1]['Return']
        _2d_previous_return = df.iloc[i-2]['Return']
        rsi = df.iloc[i]['RSI']
        if current_day_return < 0 and _1d_previous_return < 0 and _2d_previous_return < 0 and rsi < 40 and not in_position:
            df.iat[i, df.columns.get_loc('Forecast')] = 10
            df.iat[i, df.columns.get_loc('Position')] = 1
            df.iat[i, df.columns.get_loc('HoldingDay')] = 1
            in_position = True
        elif rsi > 65 and in_position:
            df.iat[i, df.columns.get_loc('Forecast')] = -10
            df.iat[i, df.columns.get_loc('Position')] = 0
            df.iat[i, df.columns.get_loc('HoldingDay')] = 0
            in_position = False
        elif df.iloc[i - 1]['HoldingDay'] >= 3 and in_position:
            df.iat[i, df.columns.get_loc('Forecast')] = -10
            df.iat[i, df.columns.get_loc('Position')] = 0
            df.iat[i, df.columns.get_loc('HoldingDay')] = 0
            in_position = False
        else:
            df.iat[i, df.columns.get_loc('Forecast')] = 0
            df.iat[i, df.columns.get_loc('Position')] = df.iat[i-1, df.columns.get_loc('Position')]
            if df.iloc[i]['Position'] == 1:
                df.iat[i, df.columns.get_loc('HoldingDay')] = df.iat[i-1, df.columns.get_loc('HoldingDay')]+1
            else:
                df.iat[i, df.columns.get_loc('HoldingDay')] = 0
                
            
    # Position sizing fixed at entry
    df["PositionSize"] = 0.0
    size = 0.0
    in_position = False
    for i in range(1, len(df)):
        f = df.iloc[i]["Forecast"]
        vol = df.iloc[i]["Volatility"]
        if not in_position and f == 10:
            # size = min(target_vol / vol, 1.0)
            size = 1
            df.iat[i, df.columns.get_loc("PositionSize")] = size
            in_position = True
        elif in_position and f == -10:
            size = 0.0
            df.iat[i, df.columns.get_loc("PositionSize")] = 0.0
            in_position = False
        else:
            df.iat[i, df.columns.get_loc("PositionSize")] = size

    # Strategy performance
    df["StrategyReturn"] = df["PositionSize"].shift(1) * df["Return"]
    df["Equity"] = (1 + df["StrategyReturn"]).cumprod()
    df["BuyHoldEquity"] = (1 + df["Return"]).cumprod()

    return df

def volatility_compress(df,rsi_period=14, target_vol=0.10):
    df['Return'] = df['Close'].pct_change()
    df['Volatility'] = df['Return'].rolling(20).std()*np.sqrt(252)
    df['Weekday'] = df.index.dayofweek
    df['MA_Short'] = df['Close'].rolling(window=10).mean()
    df['MA_Long'] = df['Close'].rolling(window=50).mean()
    df['DailyRange'] = 100*(df['High']-df['Low'])/df['Close']
    # RSI Calculation
    delta = df["Close"].diff()
    gain = delta.where(delta > 0, 0)
    loss = -delta.where(delta < 0, 0)
    avg_gain = gain.rolling(window=rsi_period).mean()
    avg_loss = loss.rolling(window=rsi_period).mean()
    rs = avg_gain / avg_loss
    df["RSI"] = 100 - (100 / (1 + rs))
    #making signal
    df['EntryPrice'] =0
    df['Forecast']= 0
    df['Position']= 0
    df['HoldingDay'] = 0
    in_position = False
    
    for i in range(5,len(df)):
        #if last 5 days have very low range
        if (
            not in_position and 
            df.iloc[i-1]['DailyRange'] <2 and
            df.iloc[i-2]['DailyRange'] <2 and
            df.iloc[i-3]['DailyRange'] <2 and
            df.iloc[i-4]['DailyRange'] <2 and
            df.iloc[i-5]['DailyRange'] <2 and
            df.iloc[i]['Close'] > df.iloc[i-1]['High']
        ):
            df.iat[i, df.columns.get_loc('Forecast')]= 10
            df.iat[i, df.columns.get_loc('Position')]= 1
            df.iat[i, df.columns.get_loc('HoldingDay')]= 1
            df.iat[i, df.columns.get_loc('EntryPrice')]= df.iat[i, df.columns.get_loc('Close')]
            in_position = True
        elif in_position and (df.iloc[i]['Close'] < df.iat[i, df.columns.get_loc('EntryPrice')] or df.iloc[i-1]['HoldingDay'] >=3):
            df.iat[i, df.columns.get_loc('Forecast')]= -10
            df.iat[i, df.columns.get_loc('Position')]= 0
            df.iat[i, df.columns.get_loc('HoldingDay')]= 0
            df.iat[i, df.columns.get_loc('EntryPrice')] = 0
            in_position = False
        else:
            df.iat[i, df.columns.get_loc('Forecast')]= 0
            df.iat[i, df.columns.get_loc('Position')] = df.iat[i-1, df.columns.get_loc('Position')]
            if in_position:
                df.iat[i, df.columns.get_loc('HoldingDay')]= df.iat[i-1, df.columns.get_loc('HoldingDay')]+1
                df.iat[i, df.columns.get_loc('EntryPrice')] = df.iat[i-1, df.columns.get_loc('EntryPrice')]
            
    #Logic part here
    # Position sizing fixed at entry
    df["PositionSize"] = 0.0
    size = 0.0
    in_position = False
    for i in range(1, len(df)):
        f = df.iloc[i]["Forecast"]
        vol = df.iloc[i]["Volatility"]
        if not in_position and f == 10:
            # size = min(target_vol / vol, 1.0)
            size = 1
            df.iat[i, df.columns.get_loc("PositionSize")] = size
            in_position = True
        elif in_position and f == -10:
            size = 0.0
            df.iat[i, df.columns.get_loc("PositionSize")] = 0.0
            in_position = False
        else:
            df.iat[i, df.columns.get_loc("PositionSize")] = size

    # Strategy performance
    df["StrategyReturn"] = df["PositionSize"].shift(1) * df["Return"]
    df["Equity"] = (1 + df["StrategyReturn"]).cumprod()
    df["BuyHoldEquity"] = (1 + df["Return"]).cumprod()

    return df
