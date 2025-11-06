import os
import pandas as pd
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import numpy as np
from datetime import datetime, time, timedelta
import sys
import re
import copy
import warnings
warnings.filterwarnings("ignore")


def browse_folder():
    folder_path = filedialog.askdirectory(title="Select Raw Data Folder")
    raw_path.set(folder_path)

def update_label_content(new_text):
    indicator_label.config(text=new_text)

def convert_time_to_candle(time_str: str) -> int:
    try:
        parts = time_str.strip().split(":")
        if len(parts) != 3:
            raise ValueError(f"Invalid time format: {time_str}. Expected HH:MM:SS")
        hour, minute, second = (int(p) for p in parts)
    except Exception:
        raise ValueError(f"Invalid time format: {time_str}")
    if not (0 <= hour < 24 and 0 <= minute < 60):
        raise ValueError(f"Invalid time value: {time_str}")
    base_minutes = 9 * 60 + 15
    max_minutes = 15 * 60 + 29
    current_minutes = hour * 60 + minute
    if current_minutes < base_minutes:
        raise ValueError(f"Time before 09:15 not allowed: {time_str}")
    if current_minutes > max_minutes:
        raise ValueError(f"Time after 15:29 not allowed: {time_str}")
    return (current_minutes - base_minutes) + 1

def convert_candle_to_time(candle: int) -> str:
    base_minutes = 9 * 60 + 15
    max_candle = (15 * 60 + 29) - base_minutes + 1
    if candle < 1:
        raise ValueError(f"Candle number must be >= 1: {candle}")
    if candle > max_candle:
        raise ValueError(f"Candle number too high: {candle}")
    total_minutes = base_minutes + (candle - 1)
    hour = total_minutes // 60
    minute = total_minutes % 60
    return f"{hour:02d}:{minute:02d}"

def format_data():
    
    skipped_rows = []
    
    def fill_missing_candles(df):
        output = []
        start_time = datetime(1900, 1, 1, 9, 15, 59)  # Change this to your desired start time
        timelist = [(start_time + timedelta(minutes=i-1)) for i in range(1, 376)]
        time_df = pd.DataFrame({'TIME' : timelist})

        grouped = df.groupby(['DATE', 'SYMBOL', 'EXPIRY_DATE', 'OPTION_TYPE', 'STRIKE_PRICE']).agg(COUNT=('TIME', 'count')).reset_index()
        for index,row in grouped.iterrows():
            if row.COUNT == 375:
                inner_df = df[(df['DATE'] == row.DATE) & (df['SYMBOL'] == row.SYMBOL) & (df['EXPIRY_DATE'] == row.EXPIRY_DATE) & (df['OPTION_TYPE'] == row.OPTION_TYPE) & (df['STRIKE_PRICE'] == row.STRIKE_PRICE)].reset_index(drop=True)
                inner_df['CUMMULATIVE_VOLUME'] =  inner_df['VOLUME_IN_LOT'].cumsum()
                output.append(inner_df.copy())
            else:
                inner_df = df[(df['DATE'] == row.DATE) & (df['SYMBOL'] == row.SYMBOL) & (df['EXPIRY_DATE'] == row.EXPIRY_DATE) & (df['OPTION_TYPE'] == row.OPTION_TYPE) & (df['STRIKE_PRICE'] == row.STRIKE_PRICE)].reset_index(drop=True)
                inner_df['TIME'] = pd.to_datetime(inner_df['TIME'], format="%H:%M:%S")
                merged = pd.merge(inner_df, time_df, how="outer", on="TIME", indicator=True)
                merged['TIME'] = merged['TIME'].dt.time
                merged['DATE'] = inner_df.iloc[0]['DATE']
                merged['DAY'] = inner_df.iloc[0]['DAY']
                merged['TIME_FRAME'] = inner_df.iloc[0]['TIME_FRAME']
                merged['INSTRUMENT'] = inner_df.iloc[0]['INSTRUMENT']
                merged['EXPIRY_MONTH'] = inner_df.iloc[0]['EXPIRY_MONTH']
                merged['EXPIRY_WEEK'] = inner_df.iloc[0]['EXPIRY_WEEK']
                merged['SYMBOL'] = inner_df.iloc[0]['SYMBOL']
                merged['EXPIRY_DATE'] = inner_df.iloc[0]['EXPIRY_DATE']
                merged['EXPIRY_DAY'] = inner_df.iloc[0]['EXPIRY_DAY']
                merged['DAYS_TO_EXPIRY'] = inner_df.iloc[0]['DAYS_TO_EXPIRY']
                merged['STRIKE_PRICE'] = inner_df.iloc[0]['STRIKE_PRICE']
                merged['OPTION_TYPE'] = inner_df.iloc[0]['OPTION_TYPE']
                merged['CANDLE_COUNT'] = merged.index + 1
                merged['LOT_SIZE'] = inner_df.iloc[0]['LOT_SIZE']
                merged['VOLUME_IN_LOT'] = merged['VOLUME_IN_LOT'].fillna(0)
                merged['CUMMULATIVE_VOLUME'] =  merged['VOLUME_IN_LOT'].cumsum()
                try:
                    merged.drop(columns=['_merge', 'TOTAL_VOLUME'],inplace=True)
                except:
                    merged.drop(columns=['_merge'],inplace=True)
                merged = merged.fillna(method='bfill')
                rows_with_nan = merged[merged.isna().any(axis=1)]

                if not rows_with_nan.empty:
                    merged = merged.fillna(method="ffill")
                                
                rows_with_nan = merged[merged.isna().any(axis=1)]
                if not rows_with_nan.empty:
                    print(merged)
                    print("This ticker has NaN values after doing bfill and ffill")
                    sys.exit()

                output.append(merged.copy())
        output_df = pd.concat(output, ignore_index=True)
        # output_df['TIME'] = pd.to_datetime(output_df['TIME'], format="%H:%M:%S").dt.time
        # output_df['CANDLE_COUNT'] = output_df['CANDLE_COUNT'].astype(str).str.zfill(3)
        # final = pd.concat([output_df, eod_df], ignore_index=True)
        # final['DATE'] = final['DATE'].dt.strftime("%Y-%m-%d")
        # final['EXPIRY_DATE'] = final['EXPIRY_DATE'].dt.strftime("%Y-%m-%d")
        # final['CANDLE_COUNT'] = np.where(final['CANDLE_COUNT'] == "XX", "376", final['CANDLE_COUNT'])
        # final['CANDLE_COUNT'] = final['CANDLE_COUNT'].astype(int)
        # final['TICKER'] = final['INSTRUMENT'] + final['SYMBOL'] + final['EXPIRY_DATE'] + final['STRIKE_PRICE'].astype(str) + final['OPTION_TYPE']
        # final = final.sort_values(['TICKER', 'CANDLE_COUNT'], ascending=[True, True])
        # final.drop(columns=['TICKER'], inplace=True)
        # final['CANDLE_COUNT'] = np.where(final['CANDLE_COUNT'] == 376, "XX", final['CANDLE_COUNT'])

        # final.to_csv(os.path.join("OUTPUT", file), index=False)
        # print(f"{file} processed successfully!")
        output.clear()
        return output_df
   
    def final_rbt_indices(df):
        min_df = df[df['TIME_FRAME'] == '1_MIN']
        min_df['STRIKE_PRICE'] = min_df['STRIKE_PRICE'].astype(str)

        sum_candle_counts = min_df.groupby(['DATE', 'SYMBOL', 'EXPIRY_DATE', 'STRIKE_PRICE', 'OPTION_TYPE']).agg(VOLUME_IN_LOT_SUM=('VOLUME_IN_LOT', 'sum')).reset_index()
        sum_candle_counts['INSTRUMENT'] = np.where(sum_candle_counts['OPTION_TYPE'] == "XX", "FUTSTK", "OPTSTK")
        sum_candle_counts['TICKER'] = sum_candle_counts['INSTRUMENT'].astype(str) + sum_candle_counts['SYMBOL'].astype(str) + sum_candle_counts['EXPIRY_DATE'].astype(str) + sum_candle_counts['STRIKE_PRICE'].astype(str) + sum_candle_counts['OPTION_TYPE'].astype(str)
        sum_candle_counts = sum_candle_counts.sort_values(['TICKER'],ascending=True).reset_index(drop=True)

        new_df = df.shift(1)
        df['DATE_MATCH'] = np.where(df['TIME_FRAME'] == "EOD",new_df['DATE'], "XX")
        df['DAY_MATCH'] = np.where(df['TIME_FRAME'] == "EOD",new_df['DAY'], "XX")
        df['INSTRUMENT_MATCH'] = np.where(df['TIME_FRAME'] == "EOD",new_df['INSTRUMENT'], "XX")
        df['EXPIRY_MONTH_MATCH'] = np.where(df['TIME_FRAME'] == "EOD",new_df['EXPIRY_MONTH'], "XX")
        df['SYMBOL_MATCH'] = np.where(df['TIME_FRAME'] == "EOD",new_df['SYMBOL'], "XX")
        df['EXPIRY_DATE_MATCH'] = np.where(df['TIME_FRAME'] == "EOD",new_df['EXPIRY_DATE'], "XX")
        df['EXPIRY_DAY_MATCH'] = np.where(df['TIME_FRAME'] == "EOD",new_df['EXPIRY_DAY'], "XX")
        df['STRIKE_PRICE_MATCH'] = np.where(df['TIME_FRAME'] == "EOD",new_df['STRIKE_PRICE'], "XX")
        df['OPTION_TYPE_MATCH'] = np.where(df['TIME_FRAME'] == "EOD",new_df['OPTION_TYPE'], "XX")
        df['LOT_SIZE_MATCH'] = np.where(df['TIME_FRAME'] == "EOD",new_df['LOT_SIZE'], "XX")

        eod_indexes = df[df['TIME_FRAME'] == "EOD"].index.to_list()
        sum_candle_counts.index = eod_indexes
        df.loc[sum_candle_counts.index, 'VOLUME_IN_LOT_SUM'] = sum_candle_counts['VOLUME_IN_LOT_SUM']
        df['VOLUME_IN_LOT_SUM'] = df['VOLUME_IN_LOT_SUM'].fillna("0")


        df['DATE_MATCH'] = np.where(df['DATE'] == df['DATE_MATCH'], "T", "F")
        df['DAY_MATCH'] = np.where(df['DAY'] == df['DAY_MATCH'], "T", "F")
        df['INSTRUMENT_MATCH'] = np.where(df['INSTRUMENT'] == df['INSTRUMENT_MATCH'], "T", "F")
        df['EXPIRY_MONTH_MATCH'] = np.where(df['EXPIRY_MONTH'] == df['EXPIRY_MONTH_MATCH'], "T", "F")
        df['SYMBOL_MATCH'] = np.where(df['SYMBOL'] == df['SYMBOL_MATCH'], "T", "F")
        df['EXPIRY_DATE_MATCH'] = np.where(df['EXPIRY_DATE'] == df['EXPIRY_DATE_MATCH'], "T", "F")
        df['EXPIRY_DAY_MATCH'] = np.where(df['EXPIRY_DAY'] == df['EXPIRY_DAY_MATCH'], "T", "F")
        df['STRIKE_PRICE_MATCH'] = np.where(df['STRIKE_PRICE'].astype(str) == df['STRIKE_PRICE_MATCH'].astype(str), "T", "F")
        df['OPTION_TYPE_MATCH'] = np.where(df['OPTION_TYPE'] == df['OPTION_TYPE_MATCH'], "T", "F")
        df['LOT_SIZE_MATCH'] = np.where(df['LOT_SIZE'].astype(str) == df['LOT_SIZE_MATCH'], "T", "F")
        df['VOLUME_IN_LOT_SUM'] = np.where(df['VOLUME_IN_LOT'].astype(float) == df['VOLUME_IN_LOT_SUM'].astype(float), "T", "F")
        
        df['DATE_MATCH'] = np.where(df['TIME_FRAME'] == "1_MIN", "", df['DATE_MATCH'])
        df['DAY_MATCH'] = np.where(df['TIME_FRAME'] == "1_MIN", "", df['DAY_MATCH'])
        df['INSTRUMENT_MATCH'] = np.where(df['TIME_FRAME'] == "1_MIN", "", df['INSTRUMENT_MATCH'])
        df['EXPIRY_MONTH_MATCH'] = np.where(df['TIME_FRAME'] == "1_MIN", "", df['EXPIRY_MONTH_MATCH'])
        df['SYMBOL_MATCH'] = np.where(df['TIME_FRAME'] == "1_MIN", "", df['SYMBOL_MATCH'])
        df['EXPIRY_DATE_MATCH'] = np.where(df['TIME_FRAME'] == "1_MIN", "", df['EXPIRY_DATE_MATCH'])
        df['EXPIRY_DAY_MATCH'] = np.where(df['TIME_FRAME'] == "1_MIN", "", df['EXPIRY_DAY_MATCH'])
        df['STRIKE_PRICE_MATCH'] = np.where(df['TIME_FRAME'] == "1_MIN", "", df['STRIKE_PRICE_MATCH'])
        df['OPTION_TYPE_MATCH'] = np.where(df['TIME_FRAME'] == "1_MIN", "", df['OPTION_TYPE_MATCH'])
        df['LOT_SIZE_MATCH'] = np.where(df['TIME_FRAME'] == "1_MIN", "", df['LOT_SIZE_MATCH'])
        df['VOLUME_IN_LOT_SUM'] = np.where(df['TIME_FRAME'] == "1_MIN", "", df['VOLUME_IN_LOT_SUM'])

        check1 = False if not(df[df['DATE_MATCH'] == "F"].empty) else True
        check2 = False if not(df[df['DAY_MATCH'] == "F"].empty) else True
        check3 = False if not(df[df['EXPIRY_MONTH_MATCH'] == "F"].empty) else True
        check4 = False if not(df[df['SYMBOL_MATCH'] == "F"].empty) else True
        check5 = False if not(df[df['EXPIRY_DATE_MATCH'] == "F"].empty) else True
        check6 = False if not(df[df['EXPIRY_DAY_MATCH'] == "F"].empty) else True
        check7 = False if not(df[df['LOT_SIZE_MATCH'] == "F"].empty) else True
        check8 = False if not(df[df['VOLUME_IN_LOT_SUM'] == "F"].empty) else True

        check9 = False if not(df[df['INSTRUMENT_MATCH'] == "F"].empty) else True
        check10 = False if not(df[df['STRIKE_PRICE_MATCH'] == "F"].empty) else True
        check11 = False if not(df[df['OPTION_TYPE_MATCH'] == "F"].empty) else True


        if check1 and check2 and check3 and check4 and check5 and check6 and check7 and check8 and check9 and check10 and check11:
            return True, df
        else:
            return False, df
    
    def final_rbt_stocks(df):
        min_df = df[df['TIME_FRAME'] == '1_MIN']
        min_df['STRIKE_PRICE'] = min_df['STRIKE_PRICE'].astype(str)

        sum_candle_counts = min_df.groupby(['DATE', 'SYMBOL', 'EXPIRY_DATE', 'STRIKE_PRICE', 'OPTION_TYPE']).agg(VOLUME_IN_LOT_SUM=('VOLUME_IN_LOT', 'sum')).reset_index()
        sum_candle_counts['INSTRUMENT'] = np.where(sum_candle_counts['OPTION_TYPE'] == "XX", "FUTSTK", "OPTSTK")
        sum_candle_counts['TICKER'] = sum_candle_counts['INSTRUMENT'].astype(str) + sum_candle_counts['SYMBOL'].astype(str) + sum_candle_counts['EXPIRY_DATE'].astype(str) + sum_candle_counts['STRIKE_PRICE'].astype(str) + sum_candle_counts['OPTION_TYPE'].astype(str)
        sum_candle_counts = sum_candle_counts.sort_values(['TICKER'],ascending=True).reset_index(drop=True)

        new_df = df.shift(1)
        df['DATE_MATCH'] = np.where(df['TIME_FRAME'] == "EOD",new_df['DATE'], "XX")
        df['DAY_MATCH'] = np.where(df['TIME_FRAME'] == "EOD",new_df['DAY'], "XX")
        df['INSTRUMENT_MATCH'] = np.where(df['TIME_FRAME'] == "EOD",new_df['INSTRUMENT'], "XX")
        df['EXPIRY_MONTH_MATCH'] = np.where(df['TIME_FRAME'] == "EOD",new_df['EXPIRY_MONTH'], "XX")
        df['SYMBOL_MATCH'] = np.where(df['TIME_FRAME'] == "EOD",new_df['SYMBOL'], "XX")
        df['EXPIRY_DATE_MATCH'] = np.where(df['TIME_FRAME'] == "EOD",new_df['EXPIRY_DATE'], "XX")
        df['EXPIRY_DAY_MATCH'] = np.where(df['TIME_FRAME'] == "EOD",new_df['EXPIRY_DAY'], "XX")
        df['STRIKE_PRICE_MATCH'] = np.where(df['TIME_FRAME'] == "EOD",new_df['STRIKE_PRICE'], "XX")
        df['OPTION_TYPE_MATCH'] = np.where(df['TIME_FRAME'] == "EOD",new_df['OPTION_TYPE'], "XX")
        df['LOT_SIZE_MATCH'] = np.where(df['TIME_FRAME'] == "EOD",new_df['LOT_SIZE'], "XX")

        eod_indexes = df[df['TIME_FRAME'] == "EOD"].index.to_list()
        sum_candle_counts.index = eod_indexes
        df.loc[sum_candle_counts.index, 'VOLUME_IN_LOT_SUM'] = sum_candle_counts['VOLUME_IN_LOT_SUM']
        df['VOLUME_IN_LOT_SUM'] = df['VOLUME_IN_LOT_SUM'].fillna("0")


        df['DATE_MATCH'] = np.where(df['DATE'] == df['DATE_MATCH'], "T", "F")
        df['DAY_MATCH'] = np.where(df['DAY'] == df['DAY_MATCH'], "T", "F")
        df['INSTRUMENT_MATCH'] = np.where(df['INSTRUMENT'] == df['INSTRUMENT_MATCH'], "T", "F")
        df['EXPIRY_MONTH_MATCH'] = np.where(df['EXPIRY_MONTH'] == df['EXPIRY_MONTH_MATCH'], "T", "F")
        df['SYMBOL_MATCH'] = np.where(df['SYMBOL'] == df['SYMBOL_MATCH'], "T", "F")
        df['EXPIRY_DATE_MATCH'] = np.where(df['EXPIRY_DATE'] == df['EXPIRY_DATE_MATCH'], "T", "F")
        df['EXPIRY_DAY_MATCH'] = np.where(df['EXPIRY_DAY'] == df['EXPIRY_DAY_MATCH'], "T", "F")
        df['STRIKE_PRICE_MATCH'] = np.where(df['STRIKE_PRICE'].astype(str) == df['STRIKE_PRICE_MATCH'].astype(str), "T", "F")
        df['OPTION_TYPE_MATCH'] = np.where(df['OPTION_TYPE'] == df['OPTION_TYPE_MATCH'], "T", "F")
        df['LOT_SIZE_MATCH'] = np.where(df['LOT_SIZE'].astype(str) == df['LOT_SIZE_MATCH'], "T", "F")
        df['VOLUME_IN_LOT_SUM'] = np.where(df['VOLUME_IN_LOT'].astype(float) == df['VOLUME_IN_LOT_SUM'].astype(float), "T", "F")
        
        df['DATE_MATCH'] = np.where(df['TIME_FRAME'] == "1_MIN", "", df['DATE_MATCH'])
        df['DAY_MATCH'] = np.where(df['TIME_FRAME'] == "1_MIN", "", df['DAY_MATCH'])
        df['INSTRUMENT_MATCH'] = np.where(df['TIME_FRAME'] == "1_MIN", "", df['INSTRUMENT_MATCH'])
        df['EXPIRY_MONTH_MATCH'] = np.where(df['TIME_FRAME'] == "1_MIN", "", df['EXPIRY_MONTH_MATCH'])
        df['SYMBOL_MATCH'] = np.where(df['TIME_FRAME'] == "1_MIN", "", df['SYMBOL_MATCH'])
        df['EXPIRY_DATE_MATCH'] = np.where(df['TIME_FRAME'] == "1_MIN", "", df['EXPIRY_DATE_MATCH'])
        df['EXPIRY_DAY_MATCH'] = np.where(df['TIME_FRAME'] == "1_MIN", "", df['EXPIRY_DAY_MATCH'])
        df['STRIKE_PRICE_MATCH'] = np.where(df['TIME_FRAME'] == "1_MIN", "", df['STRIKE_PRICE_MATCH'])
        df['OPTION_TYPE_MATCH'] = np.where(df['TIME_FRAME'] == "1_MIN", "", df['OPTION_TYPE_MATCH'])
        df['LOT_SIZE_MATCH'] = np.where(df['TIME_FRAME'] == "1_MIN", "", df['LOT_SIZE_MATCH'])
        df['VOLUME_IN_LOT_SUM'] = np.where(df['TIME_FRAME'] == "1_MIN", "", df['VOLUME_IN_LOT_SUM'])

        check1 = False if not(df[df['DATE_MATCH'] == "F"].empty) else True
        check2 = False if not(df[df['DAY_MATCH'] == "F"].empty) else True
        check3 = False if not(df[df['EXPIRY_MONTH_MATCH'] == "F"].empty) else True
        check4 = False if not(df[df['SYMBOL_MATCH'] == "F"].empty) else True
        check5 = False if not(df[df['EXPIRY_DATE_MATCH'] == "F"].empty) else True
        check6 = False if not(df[df['EXPIRY_DAY_MATCH'] == "F"].empty) else True
        check7 = False if not(df[df['LOT_SIZE_MATCH'] == "F"].empty) else True
        check8 = False if not(df[df['VOLUME_IN_LOT_SUM'] == "F"].empty) else True

        check9 = False if not(df[df['INSTRUMENT_MATCH'] == "F"].empty) else True
        check10 = False if not(df[df['STRIKE_PRICE_MATCH'] == "F"].empty) else True
        check11 = False if not(df[df['OPTION_TYPE_MATCH'] == "F"].empty) else True


        if check1 and check2 and check3 and check4 and check5 and check6 and check7 and check8 and check9 and check10 and check11:
            return True, df
        else:
            return False, df
    
    def format_futidx_fno(fno,file):
        pattern =  r'^(?!NIFTYMID|NIFTYIT|NIFTYNXT)(BANKNIFTY|NIFTY|MIDCPNIFTY|FINNIFTY).*FUT\.NFO$'
        fno_idx = fno[fno['TICKER'].str.match(pattern)]
        def extract_info(ticker):
            pattern = r"^([A-Za-z]+)(\d{2}[A-Za-z]{3}\d{2})FUT.NFO$"
            match = re.match(pattern, ticker)
            if match:
                return match.group(1), match.group(2)  # SYMBOL, EXPIRY_DATE
            print(ticker)
            sys.exit()
            return None, None
        
        fno_idx[['SYMBOL', 'GFD_EXP_DATE']] = fno_idx['TICKER'].apply(lambda x: pd.Series(extract_info(x)))
        fno_idx = fno_idx[fno_idx['SYMBOL'].isin(['NIFTY','MIDCPNIFTY','FINNIFTY','BANKNIFTY'])]
        fno_idx['STRIKE_PRICE'] = "XX"
        fno_idx['OPTION_TYPE'] = "XX"
        fno_idx['EXPIRY_WEEK'] = "XX"
        fno_idx['INSTRUMENT'] = "FUT_IDX"
        merged_fno_idx= pd.merge(fno_idx, fut_idx_reference_file, 
            left_on=['SYMBOL', 'DATE', 'GFD_EXP_DATE'], 
            right_on=['SYMBOL', 'DATE', 'GFD_EXP_DATE'],
            how='left',indicator=True)
        unmatched_rows = merged_fno_idx[merged_fno_idx['_merge'] == 'left_only']
       
        if not unmatched_rows.empty:
            unmatched_rows.to_csv(os.path.join(rows_errors_path,f"FUTIDX_ERROR_{file}.csv"),index=False)
        merged_fno_idx = merged_fno_idx[merged_fno_idx['_merge'] != 'left_only']
        merged_fno_idx.drop(columns=['_merge'], inplace=True)
        fut_idx_filtered = merged_fno_idx.copy()
        if fut_idx_filtered.empty:
            return pd.DataFrame()
        
        fut_idx_filtered = fut_idx_filtered.loc[:, ~fut_idx_filtered.columns.duplicated()]
        fut_idx_filtered['TIME'] = pd.to_datetime(fut_idx_filtered['TIME'], format='%H:%M:%S').dt.time
        fut_idx_filtered['CANDLE_COUNT'] = fut_idx_filtered['TIME'].map(candleSequenceMap).fillna(-1).astype(int)

        fut_idx_filtered['EXPIRY_DAY'] = fut_idx_filtered['EXPIRY_DT'].dt.day_name().str.upper()
        fut_idx_filtered['DAY'] = fut_idx_filtered['DATE'].dt.day_name().str.upper()
        fut_idx_filtered['TIME_FRAME'] = "1_MIN"
        fut_idx_filtered['DAYS_TO_EXPIRY'] = (fut_idx_filtered['EXPIRY_DT'] - fut_idx_filtered['DATE']).dt.days
        fut_idx_filtered = fut_idx_filtered[['DATE', 'DAY', 'TIME_FRAME', 'INSTRUMENT', 'EXPIRY_MONTH', 'EXPIRY_WEEK', 'SYMBOL', 'EXPIRY_DT', 'EXPIRY_DAY', 'DAYS_TO_EXPIRY', 'OPTION_TYPE', 'STRIKE_PRICE', 'CANDLE_COUNT','TIME', 'OPEN', 'HIGH', 'LOW', 'CLOSE', 'VOLUME', 'LOT_SIZE']]
        def process_filtered_data(df):
            filtered_df = df[df['CANDLE_COUNT'] == -1]
            new_result = filtered_df.groupby(['SYMBOL', 'EXPIRY_DT']).agg(sum=('VOLUME', 'sum'),count=('VOLUME', 'count'),index=('VOLUME', lambda x: x.index[-1])).reset_index()
            for index,row in new_result.iterrows():

                # Extract values from the row
                symbol = row['SYMBOL']
                expiry_date = row['EXPIRY_DT']
                sum_value = row['sum']
                row_index = row['index']
                
                # Group by the required columns in df to find matching rows
                group = df[(df['SYMBOL'] == symbol) &
                        (df['EXPIRY_DT'] == expiry_date)]
                if not group[group['CANDLE_COUNT'] != -1].empty:
                    grouped_filtered = group[group['CANDLE_COUNT'] != -1]
                    df.at[grouped_filtered.index[-1], 'VOLUME'] += sum_value
                else:
                    df.at[row_index, 'VOLUME'] = sum_value
                    df.at[row_index, 'TIME'] = "15:29:59"
                    df.at[row_index, 'CANDLE_COUNT'] = 375
            df = df[df['CANDLE_COUNT'] != -1]
            return df

        # Process futures and options data
        volume_merged_fut_idx = process_filtered_data(fut_idx_filtered)
        print(volume_merged_fut_idx)
        volume_merged_fut_idx['VOLUME_IN_LOT'] = volume_merged_fut_idx['VOLUME']/volume_merged_fut_idx['LOT_SIZE']
        temp = volume_merged_fut_idx[volume_merged_fut_idx['VOLUME_IN_LOT'].astype(int) / volume_merged_fut_idx['VOLUME_IN_LOT'] != 1]
        if not temp.empty:
            temp.to_csv(os.path.join(decimal_errors_path, f"FUTIDX_DECIMAL_ERROR_{file}.csv"))
        volume_merged_fut_idx.rename(columns={'EXPIRY_DT'  : 'EXPIRY_DATE'}, inplace=True)
        return volume_merged_fut_idx

    def clean_fno(fno):
        fno.columns = fno.columns.str.strip().str.upper()
        try:
            fno['DATE'] = pd.to_datetime(fno['DATE'], format="%d-%m-%Y")
        except:
            try:
                fno['DATE'] = pd.to_datetime(fno['DATE'], format="%Y-%m-%d")
            except:
                try:
                    fno['DATE'] = pd.to_datetime(fno['DATE'], format="%d/%m/%Y")
                except:
                    fno['DATE'] = pd.to_datetime(fno['DATE'], format="%Y/%m/%d")
        return fno

    def format_optidx_fno(fno,file):
        pattern =  r'^(?!NIFTYMID|NIFTYIT)(BANKNIFTY|NIFTY|MIDCPNIFTY|FINNIFTY).*?(PE|CE)\.NFO$'
        opt_idx = fno[fno['TICKER'].str.match(pattern)]

        string_columns = ['TICKER', 'TIME']
        opt_idx[string_columns] = opt_idx[string_columns].astype(str)
        opt_idx[string_columns] = opt_idx[string_columns].apply(lambda x: x.str.strip())
        
        def extract_info(tickers):
            df = pd.DataFrame({'TICKER': tickers})
            pattern = r"^(.*?)(\d{2}[A-Z]{3}\d{2})(\d+(\.\d+)?)(PE\.NFO|CE\.NFO|FUT\.NFO)$"
            extracted = df['TICKER'].str.extract(pattern)
            
            # Assign extracted groups to new columns
            df['SYMBOL'] = extracted[0].str.strip()
            df['GFD_EXP_DATE'] = extracted[1]
            df['STRIKE_PRICE'] = extracted[2].astype(float)
            df['OPTION_TYPE'] = extracted[4].str[:2]
            return df
        
        result_df = pd.DataFrame(extract_info(opt_idx['TICKER'].tolist()))

        opt_idx = opt_idx.reset_index(drop=True)
        result_df = result_df.reset_index(drop=True)
            
        opt_idx['SYMBOL'] = result_df['SYMBOL']
        opt_idx['GFD_EXP_DATE'] = result_df['GFD_EXP_DATE']
        opt_idx['STRIKE_PRICE'] = result_df['STRIKE_PRICE']
        opt_idx['OPTION_TYPE'] = result_df['OPTION_TYPE']
        opt_idx = opt_idx[opt_idx['SYMBOL'].isin(['NIFTY','MIDCPNIFTY','FINNIFTY','BANKNIFTY'])]
        opt_idx = opt_idx[['DATE','TICKER','SYMBOL','TIME','OPEN','HIGH','LOW','CLOSE','VOLUME','GFD_EXP_DATE', 'STRIKE_PRICE', 'OPTION_TYPE']]

        merged_opt_idx= pd.merge(opt_idx,opt_idx_reference_file, 
            left_on=['SYMBOL', 'DATE', 'GFD_EXP_DATE', 'OPTION_TYPE'], 
            right_on=['SYMBOL', 'DATE', 'GFD_EXP_DATE', 'OPTION_TYPE'],
            how='left',indicator=True)
            
        merged_df = merged_opt_idx[merged_opt_idx['_merge'] == "both"].drop_duplicates()
        unmatched_rows = merged_opt_idx[merged_opt_idx['_merge'] != "both"]
        if not unmatched_rows.empty:
            unmatched_rows.to_csv(os.path.join(rows_errors_path,f"OPTIDX_ERROR_{file}.csv"),index=False)
        merged_df.drop(columns=['_merge'], inplace=True)

        opt_idx_filtered = merged_df.copy()
        if opt_idx_filtered.empty:
            return pd.DataFrame()
        opt_idx_filtered['INSTRUMENT'] = "OPT_IDX"
        opt_idx_filtered['TIME'] = pd.to_datetime(opt_idx_filtered['TIME'], format='%H:%M:%S').dt.time
        opt_idx_filtered['CANDLE_COUNT'] = opt_idx_filtered['TIME'].map(candleSequenceMap).fillna(-1).astype(int)
        opt_idx_filtered['EXPIRY_DAY'] = opt_idx_filtered['EXPIRY_DT'].dt.day_name().str.upper()
        opt_idx_filtered['DAY'] = opt_idx_filtered['DATE'].dt.day_name().str.upper()
        opt_idx_filtered['TIME_FRAME'] = "1_MIN"
        opt_idx_filtered['DAYS_TO_EXPIRY'] = (opt_idx_filtered['EXPIRY_DT'] - opt_idx_filtered['DATE']).dt.days

        def process_filtered_data(df):
            filtered_df = df[df['CANDLE_COUNT'] == -1]
            new_result = filtered_df.groupby(['SYMBOL', 'OPTION_TYPE', 'STRIKE_PRICE', 'EXPIRY_DT']).agg(sum=('VOLUME', 'sum'),count=('VOLUME', 'count'),index=('VOLUME', lambda x: x.index[-1])).reset_index()
            for index,row in new_result.iterrows():

                # Extract values from the row
                symbol = row['SYMBOL']
                option_type = row['OPTION_TYPE']
                strike_price = row['STRIKE_PRICE']
                expiry_date = row['EXPIRY_DT']
                sum_value = row['sum']
                row_index = row['index']
                
                # Group by the required columns in df to find matching rows
                group = df[(df['SYMBOL'] == symbol) &
                        (df['OPTION_TYPE'] == option_type) &
                        (df['STRIKE_PRICE'] == strike_price) &
                        (df['EXPIRY_DT'] == expiry_date)]
                if not group[group['CANDLE_COUNT'] != -1].empty:
                    grouped_filtered = group[group['CANDLE_COUNT'] != -1]
                    df.at[grouped_filtered.index[-1], 'VOLUME'] += sum_value
                else:
                    df.at[row_index, 'VOLUME'] = sum_value
                    df.at[row_index, 'TIME'] = "15:29:59"
                    df.at[row_index, 'CANDLE_COUNT'] = 375
            df = df[df['CANDLE_COUNT'] != -1]
            return df
        # Process futures and options data
        volume_merged_opt_idx = process_filtered_data(opt_idx_filtered)
        volume_merged_opt_idx['VOLUME_IN_LOT'] = volume_merged_opt_idx['VOLUME']/volume_merged_opt_idx['LOT_SIZE']

        temp = volume_merged_opt_idx[volume_merged_opt_idx['VOLUME_IN_LOT'].astype(int) / volume_merged_opt_idx['VOLUME_IN_LOT'] != 1]
        if not temp.empty:
            temp.to_csv(os.path.join(decimal_errors_path, f"OPTIDX_DECIMAL_ERROR_{file}.csv"))
        # Vectorized rounding
        volume_merged_opt_idx[['OPEN', 'HIGH', 'LOW', 'CLOSE']] = volume_merged_opt_idx[['OPEN', 'HIGH', 'LOW', 'CLOSE']].round(2)
        volume_merged_opt_idx[['OPEN', 'HIGH', 'LOW', 'CLOSE']] = volume_merged_opt_idx[['OPEN', 'HIGH', 'LOW', 'CLOSE']].applymap(lambda x: '{:.2f}'.format(x))
        volume_merged_opt_idx.rename(columns={'EXPIRY_DT' : 'EXPIRY_DATE'}, inplace=True)
        volume_merged_opt_idx = volume_merged_opt_idx[['DATE', 'DAY', 'TIME_FRAME', 'INSTRUMENT', 'EXPIRY_MONTH', 'EXPIRY_WEEK', 'SYMBOL', 'EXPIRY_DATE', 'EXPIRY_DAY', 'DAYS_TO_EXPIRY', 'OPTION_TYPE', 'STRIKE_PRICE', 'CANDLE_COUNT', 'TIME', 'OPEN', 'HIGH', 'LOW', 'CLOSE', 'VOLUME', 'LOT_SIZE', 'VOLUME_IN_LOT']].drop_duplicates()    

        return volume_merged_opt_idx

    def format_futstk_fno(fno,file):
        pattern = r'.*(FUT\.NFO)$'
        exclude_pattern = r'^(BANKNIFTY|NIFTY|MIDCPNIFTY|FINNIFTY|NIFTYMID|NIFTYMID|NIFTYNXT)'
        fno_fut_stocks = fno[fno['TICKER'].str.match(pattern) & ~fno['TICKER'].str.match(exclude_pattern)]
        string_columns = ['TICKER', 'TIME']
        fno_fut_stocks[string_columns] = fno_fut_stocks[string_columns].astype(str)
        fno_fut_stocks[string_columns] = fno_fut_stocks[string_columns].apply(lambda x: x.str.strip())
        
        def extract_info(tickers):
            symbols = []
            expiry_dates = []
            
            for ticker in tickers:
                match_symbol = re.search(r'^(.*?)(\d{2})([A-Z]{3})(\d{2})FUT\.NFO$', ticker)
                match_expiry = re.search(r"^(.*?)(\d{2}[A-Z]{3}\d{2})(PE\.NFO|CE\.NFO|FUT\.NFO)$", ticker)

                # Extract symbol
                if match_symbol:
                    symbols.append(match_symbol.group(1))
                else:
                    print(f"Symbol extraction failed for: {ticker}")
                    sys.exit()

                # Extract expiration date
                if match_expiry:
                    expiry_dates.append(match_expiry.group(2))

                else:
                    print(f"Expiration extraction failed for: {ticker}")
                    sys.exit()

            return symbols, expiry_dates
        # Use the new function with a list comprehension
        fno_fut_stocks['SYMBOL'], fno_fut_stocks['GFD_EXP_DATE'] = extract_info(fno_fut_stocks['TICKER'].tolist())
        fno_fut_stocks['STRIKE_PRICE'] = "XX"
        fno_fut_stocks['OPTION_TYPE'] = "XX"
        fno_fut_stocks['EXPIRY_WEEK'] = "XX"
        fno_fut_stocks['INSTRUMENT'] = "FUT_STK"

        merged_fno_fut_stk = pd.merge(fno_fut_stocks, fut_stk_reference_file, 
            left_on=['SYMBOL', 'DATE', 'GFD_EXP_DATE'], 
            right_on=['SYMBOL', 'DATE', 'GFD_EXP_DATE'],
            how='left',indicator=True)
        unmatched_rows = merged_fno_fut_stk[merged_fno_fut_stk['_merge'] == 'left_only']
        if not unmatched_rows.empty:
            unmatched_rows.to_csv(os.path.join(rows_errors_path,f"FUTSTK_ERROR_{file}.csv"),index=False)
        merged_fno_fut_stk = merged_fno_fut_stk[merged_fno_fut_stk['_merge'] != 'left_only']
        merged_fno_fut_stk.drop(columns=['_merge'], inplace=True)
        fno_fut_filtered = merged_fno_fut_stk.drop_duplicates().copy()

        fno_fut_filtered['TIME'] = pd.to_datetime(fno_fut_filtered['TIME'], format='%H:%M:%S').dt.time
        fno_fut_filtered['CANDLE_COUNT'] = fno_fut_filtered['TIME'].map(candleSequenceMap).fillna(-1).astype(int)
        fno_fut_filtered['EXPIRY_DAY'] = fno_fut_filtered['EXPIRY_DT'].dt.day_name().str.upper()
        fno_fut_filtered['DAY'] = fno_fut_filtered['DATE'].dt.day_name().str.upper()
        fno_fut_filtered['TIME_FRAME'] = "1_MIN"
        fno_fut_filtered['DAYS_TO_EXPIRY'] = (fno_fut_filtered['EXPIRY_DT'] - fno_fut_filtered['DATE']).dt.days
        
        def process_filtered_data(df):
            filtered_df = df[df['CANDLE_COUNT'] == -1]
            new_result = filtered_df.groupby(['SYMBOL', 'EXPIRY_DT']).agg(sum=('VOLUME', 'sum'),count=('VOLUME', 'count'),index=('VOLUME', lambda x: x.index[-1])).reset_index()
            for index,row in new_result.iterrows():
                # Extract values from the row
                symbol = row['SYMBOL']
                expiry_date = row['EXPIRY_DT']
                sum_value = row['sum']
                row_index = row['index']
                
                # Group by the required columns in df to find matching rows
                group = df[(df['SYMBOL'] == symbol) &
                        (df['EXPIRY_DT'] == expiry_date)]
                if not group[group['CANDLE_COUNT'] != -1].empty:
                    grouped_filtered = group[group['CANDLE_COUNT'] != -1]
                    df.at[grouped_filtered.index[-1], 'VOLUME'] += sum_value
                else:
                    df.at[row_index, 'VOLUME'] = sum_value
                    df.at[row_index, 'TIME'] = "15:29:59"
                    df.at[row_index, 'CANDLE_COUNT'] = 375
            df = df[df['CANDLE_COUNT'] != -1]
            return df
        
        formatted_fno_stk = process_filtered_data(fno_fut_filtered)
        formatted_fno_stk[['OPEN', 'HIGH', 'LOW', 'CLOSE']] = formatted_fno_stk[['OPEN', 'HIGH', 'LOW', 'CLOSE']].round(2)
        formatted_fno_stk[['OPEN', 'HIGH', 'LOW', 'CLOSE']] = formatted_fno_stk[['OPEN', 'HIGH', 'LOW', 'CLOSE']].applymap(lambda x: '{:.2f}'.format(x))
        formatted_fno_stk['VOLUME_IN_LOT'] = formatted_fno_stk['VOLUME']/formatted_fno_stk['LOT_SIZE']
        temp = formatted_fno_stk[formatted_fno_stk['VOLUME_IN_LOT'] % 1 != 0]
        if not temp.empty:
            temp.to_csv(os.path.join(decimal_errors_path, f"FUTSTK_DECIMAL_ERROR_{file}.csv"))
        formatted_fno_stk.rename(columns={'EXPIRY_DT' :'EXPIRY_DATE'},inplace=True)
        formatted_fno_stk = formatted_fno_stk[['DATE', 'DAY', 'TIME_FRAME', 'INSTRUMENT', 'EXPIRY_MONTH', 'EXPIRY_WEEK', 'SYMBOL', 'EXPIRY_DATE', 'EXPIRY_DAY', 'DAYS_TO_EXPIRY', 'OPTION_TYPE', 'STRIKE_PRICE', 'CANDLE_COUNT', 'TIME', 'OPEN', 'HIGH', 'LOW', 'CLOSE', 'VOLUME', 'LOT_SIZE', 'VOLUME_IN_LOT']].drop_duplicates() 
        return formatted_fno_stk

    def format_optstk_fno(fno,file):
        pattern = r'.*(PE\.NFO|CE\.NFO)$'
        exclude_pattern = r'^(BANKNIFTY|NIFTY|MIDCPNIFTY|FINNIFTY)'
        fno_opt_stocks = fno[fno['TICKER'].str.match(pattern) & ~fno['TICKER'].str.match(exclude_pattern)]
        
        def extract_info(tickers):
            # Create a DataFrame from the tickers
            df = pd.DataFrame({'TICKER': tickers})
            pattern = r"^(.*?)(\d{2}[A-Z]{3}\d{2})(\d+(\.\d+)?)(PE\.NFO|CE\.NFO|FUT\.NFO)$"
            extracted = df['TICKER'].str.extract(pattern)
            
            # Assign extracted groups to new columns
            df['SYMBOL'] = extracted[0].str.strip()
            df['GFD_EXP_DATE'] = extracted[1]
            df['STRIKE_PRICE'] = extracted[2].astype(float)
            df['OPTION_TYPE'] = extracted[4].str[:2]
            
            return df
        
        result_df = pd.DataFrame(extract_info(fno_opt_stocks['TICKER'].tolist()))
        fno_opt_stocks = fno_opt_stocks.reset_index(drop=True)
        result_df = result_df.reset_index(drop=True)
        fno_opt_stocks['SYMBOL'] = result_df['SYMBOL']
        fno_opt_stocks['GFD_EXP_DATE'] = result_df['GFD_EXP_DATE']
        fno_opt_stocks['STRIKE_PRICE'] = result_df['STRIKE_PRICE']
        fno_opt_stocks['OPTION_TYPE'] = result_df['OPTION_TYPE']
        fno_opt_stocks['EXPIRY_WEEK'] = "XX"
        fno_opt_stocks['INSTRUMENT'] = "OPT_STK"

        fno_opt_merged = pd.merge(fno_opt_stocks, opt_stk_reference_file, 
            left_on=['SYMBOL', 'DATE', 'GFD_EXP_DATE'], 
            right_on=['SYMBOL', 'DATE', 'GFD_EXP_DATE'],
            how='left',indicator=True)
        unmatched_rows = fno_opt_merged[fno_opt_merged['_merge'] == 'left_only']
        if not unmatched_rows.empty:
            unmatched_rows.to_csv(os.path.join(rows_errors_path,f"OPTSTK_ERROR_{file}.csv"),index=False)
        fno_opt_merged = fno_opt_merged[fno_opt_merged['_merge'] != 'left_only']
        fno_opt_merged.drop(columns=['_merge'], inplace=True)
        fno_opt_filtered = fno_opt_merged.drop_duplicates().copy()

        fno_opt_filtered['TIME'] = pd.to_datetime(fno_opt_filtered['TIME'], format='%H:%M:%S').dt.time
        fno_opt_filtered['CANDLE_COUNT'] = fno_opt_filtered['TIME'].map(candleSequenceMap).fillna(-1).astype(int)
        fno_opt_filtered['EXPIRY_DAY'] = fno_opt_filtered['EXPIRY_DT'].dt.day_name().str.upper()
        fno_opt_filtered['DAY'] = fno_opt_filtered['DATE'].dt.day_name().str.upper()
        fno_opt_filtered['TIME_FRAME'] = "1_MIN"
        fno_opt_filtered['DAYS_TO_EXPIRY'] = (fno_opt_filtered['EXPIRY_DT'] - fno_opt_filtered['DATE']).dt.days

        def process_filtered_data(df):
            filtered_df = df[df['CANDLE_COUNT'] == -1]
            new_result = filtered_df.groupby(['SYMBOL', 'OPTION_TYPE', 'STRIKE_PRICE', 'EXPIRY_DT']).agg(sum=('VOLUME', 'sum'),count=('VOLUME', 'count'),index=('VOLUME', lambda x: x.index[-1])).reset_index()
            for index,row in new_result.iterrows():
                # Extract values from the row
                symbol = row['SYMBOL']
                option_type = row['OPTION_TYPE']
                strike_price = row['STRIKE_PRICE']
                expiry_date = row['EXPIRY_DT']
                sum_value = row['sum']
                row_index = row['index']
                
                # Group by the required columns in df to find matching rows
                group = df[(df['SYMBOL'] == symbol) &
                        (df['OPTION_TYPE'] == option_type) &
                        (df['STRIKE_PRICE'] == strike_price) &
                        (df['EXPIRY_DT'] == expiry_date)]
                if not group[group['CANDLE_COUNT'] != -1].empty:
                    grouped_filtered = group[group['CANDLE_COUNT'] != -1]
                    df.at[grouped_filtered.index[-1], 'VOLUME'] += sum_value
                else:
                    df.at[row_index, 'VOLUME'] = sum_value
                    df.at[row_index, 'TIME'] = "15:29:59"
                    df.at[row_index, 'CANDLE_COUNT'] = 375
            df = df[df['CANDLE_COUNT'] != -1]
            return df
        
        formatted_fno_stk = process_filtered_data(fno_opt_filtered)
        formatted_fno_stk[['OPEN', 'HIGH', 'LOW', 'CLOSE']] = formatted_fno_stk[['OPEN', 'HIGH', 'LOW', 'CLOSE']].round(2)
        formatted_fno_stk[['OPEN', 'HIGH', 'LOW', 'CLOSE']] = formatted_fno_stk[['OPEN', 'HIGH', 'LOW', 'CLOSE']].applymap(lambda x: '{:.2f}'.format(x))
        formatted_fno_stk['VOLUME_IN_LOT'] = formatted_fno_stk['VOLUME']/formatted_fno_stk['LOT_SIZE']
        temp = formatted_fno_stk[formatted_fno_stk['VOLUME_IN_LOT'].astype(int) / formatted_fno_stk['VOLUME_IN_LOT'] != 1]
        if not temp.empty:
            temp.to_csv(os.path.join(decimal_errors_path, f"OPTSTK_DECIMAL_ERROR_{file}.csv"))
        formatted_fno_stk.rename(columns={'EXPIRY_DT' :'EXPIRY_DATE'},inplace=True)
        formatted_fno_stk = formatted_fno_stk[['DATE', 'DAY', 'TIME_FRAME', 'INSTRUMENT', 'EXPIRY_MONTH', 'EXPIRY_WEEK', 'SYMBOL', 'EXPIRY_DATE', 'EXPIRY_DAY', 'DAYS_TO_EXPIRY', 'OPTION_TYPE', 'STRIKE_PRICE', 'CANDLE_COUNT', 'TIME', 'OPEN', 'HIGH', 'LOW', 'CLOSE', 'VOLUME', 'LOT_SIZE', 'VOLUME_IN_LOT']]
        return formatted_fno_stk

    def format_eod(eod):
        eod.columns = eod.columns.str.upper()
        eod = eod[eod['VOLUME'] != 0]
        
        try:
            eod['DATE'] = pd.to_datetime(eod['DATE'], format="%d-%m-%Y")
        except:
            try:
                eod['DATE'] = pd.to_datetime(eod['DATE'], format="%Y-%m-%d")
            except:
                try:
                    eod['DATE'] = pd.to_datetime(eod['DATE'], format="%d/%m/%Y")
                except:
                    eod['DATE'] = pd.to_datetime(eod['DATE'], format="%Y/%m/%d")

        futures = eod[eod['TICKER'].str.endswith("FUT.NFO")]
        def extract_info(ticker):
            pattern = r"^(.*?)(\d{2}[A-Za-z]{3}\d{2})FUT\.NFO$"
            match = re.match(pattern, ticker)
            if match:
                return match.group(1), match.group(2)  # SYMBOL, EXPIRY_DATE
            print("Error", ticker)
            sys.exit()
        futures[['SYMBOL', 'GFD_EXP_DATE']] = futures['TICKER'].apply(lambda x: pd.Series(extract_info(x)))
        futures['STRIKE_PRICE'] = "XX"
        futures['OPTION_TYPE'] = "XX"
        futures = futures[['DATE','TICKER','SYMBOL','OPEN','HIGH','LOW','CLOSE','VOLUME','GFD_EXP_DATE', 'STRIKE_PRICE', 'OPTION_TYPE']]
        
        options = eod[eod['TICKER'].str.endswith("E.NFO")]
        def extract_info(tickers):
            df = pd.DataFrame({'TICKER': tickers})
            pattern = r"^(.*?)(\d{2}[A-Z]{3}\d{2})(\d+(\.\d+)?)(PE\.NFO|CE\.NFO|FUT\.NFO)$"
            extracted = df['TICKER'].str.extract(pattern)
            
            # Assign extracted groups to new columns
            df['SYMBOL'] = extracted[0].str.strip()
            df['GFD_EXP_DATE'] = extracted[1]
            df['STRIKE_PRICE'] = extracted[2].astype(float)
            df['OPTION_TYPE'] = extracted[4].str[:2]
            return df
        result_df = pd.DataFrame(extract_info(options['TICKER'].tolist()))
        options['SYMBOL'] = result_df['SYMBOL'].tolist()
        options['GFD_EXP_DATE'] = result_df['GFD_EXP_DATE'].tolist()
        options['STRIKE_PRICE'] = result_df['STRIKE_PRICE'].tolist()
        options['OPTION_TYPE'] = result_df['OPTION_TYPE'].tolist()
        options = options[['DATE','TICKER','SYMBOL','OPEN','HIGH','LOW','CLOSE','VOLUME','GFD_EXP_DATE', 'STRIKE_PRICE', 'OPTION_TYPE']]

        eod = pd.concat([futures,options],ignore_index=True).reset_index(drop=True)


        futidx = eod[eod['TICKER'].str.endswith("FUT.NFO") & eod['TICKER'].str.startswith(('BANKNIFTY', 'NIFTY', 'FINNIFTY','MIDCPNIFTY'))]
        merged_futidx_df = pd.merge(futidx,fut_idx_reference_file, 
            left_on=['DATE','SYMBOL', 'GFD_EXP_DATE'], 
            right_on=['DATE','SYMBOL', 'GFD_EXP_DATE'],
            how='left',indicator=True)
        skipped_rows.append(merged_futidx_df[merged_futidx_df['_merge'] != "both"])
        merged_futidx_df = merged_futidx_df[merged_futidx_df['_merge'] == "both"].drop_duplicates()
        merged_futidx_df = merged_futidx_df.loc[:, ~merged_futidx_df.columns.duplicated()]
        merged_futidx_df['INSTRUMENT'] = "FUT_IDX"
        merged_futidx_df['EXPIRY_WEEK'] = "XX"

        futstk = eod[eod['TICKER'].str.endswith("FUT.NFO") & ~eod['TICKER'].str.startswith(('BANKNIFTY', 'NIFTY', 'FINNIFTY','MIDCPNIFTY'))]
        merged_futstk_df = pd.merge(futstk,fut_stk_reference_file, 
            left_on=['DATE', 'SYMBOL', 'GFD_EXP_DATE'], 
            right_on=['DATE','SYMBOL', 'GFD_EXP_DATE'],
            how='left',indicator=True)
        skipped_rows.append(merged_futstk_df[merged_futstk_df['_merge'] != "both"])
        merged_futstk_df = merged_futstk_df[merged_futstk_df['_merge'] == "both"].drop_duplicates()
        merged_futstk_df = merged_futstk_df.loc[:, ~merged_futstk_df.columns.duplicated()]
        merged_futstk_df['INSTRUMENT'] = "FUT_STK"
        merged_futstk_df['EXPIRY_WEEK'] = "XX"

        optstk = eod[eod['TICKER'].str.endswith("E.NFO") & ~eod['TICKER'].str.startswith(('BANKNIFTY', 'NIFTY', 'FINNIFTY','MIDCPNIFTY'))]
        merged_optstk_df = pd.merge(optstk,opt_stk_reference_file, 
            left_on=['DATE', 'SYMBOL', 'GFD_EXP_DATE'], 
            right_on=['DATE', 'SYMBOL', 'GFD_EXP_DATE'],
            how='left',indicator=True)
        skipped_rows.append(merged_optstk_df[merged_optstk_df['_merge'] != "both"])
        merged_optstk_df = merged_optstk_df[merged_optstk_df['_merge'] == "both"].drop_duplicates()
        merged_optstk_df['INSTRUMENT'] = "OPT_STK"
        merged_optstk_df['EXPIRY_WEEK'] = "XX"

        optidx = eod[eod['TICKER'].str.endswith("E.NFO") & eod['TICKER'].str.startswith(('BANKNIFTY', 'NIFTY', 'FINNIFTY','MIDCPNIFTY'))]
        merged_optidx_df = pd.merge(optidx,opt_idx_reference_file, 
            left_on=['DATE', 'SYMBOL', 'GFD_EXP_DATE', 'OPTION_TYPE'], 
            right_on=['DATE', 'SYMBOL', 'GFD_EXP_DATE', 'OPTION_TYPE'],
            how='left',indicator=True)
        skipped_rows.append(merged_optidx_df[merged_optidx_df['_merge'] != "both"])
        merged_optidx_df = merged_optidx_df[merged_optidx_df['_merge'] == "both"].drop_duplicates()
        merged_optidx_df['INSTRUMENT'] = "OPT_IDX"

        formatted_eod = pd.concat([merged_futidx_df,merged_optidx_df,merged_optstk_df,merged_futstk_df],ignore_index=True).reset_index(drop=True).drop_duplicates()
        formatted_eod.rename(columns={'EXPIRY_DT' : 'EXPIRY_DATE'},inplace=True)
        formatted_eod['TIME_FRAME'] = "EOD"
        formatted_eod['DAY'] = formatted_eod['DATE'].dt.day_name().str.upper()
        formatted_eod['EXPIRY_DAY'] = formatted_eod['EXPIRY_DATE'].dt.day_name().str.upper()
        formatted_eod['DAYS_TO_EXPIRY'] = (formatted_eod['EXPIRY_DATE'] - formatted_eod['DATE']).dt.days
        formatted_eod.rename(columns={'VOLUME' : 'VOLUME_IN_LOT'},inplace=True)
        formatted_eod['TIME'] = "XX"
        formatted_eod['CANDLE_COUNT'] = "XX"
        formatted_eod = formatted_eod[[ 'DATE', 'DAY', 'TIME_FRAME', 'INSTRUMENT', 'EXPIRY_MONTH', 'EXPIRY_WEEK', 'SYMBOL', 'EXPIRY_DATE', 'EXPIRY_DAY', 'DAYS_TO_EXPIRY', 'STRIKE_PRICE', 'OPTION_TYPE', 'CANDLE_COUNT', 'TIME', 'OPEN', 'HIGH', 'LOW', 'CLOSE', 'LOT_SIZE', 'VOLUME_IN_LOT']].drop_duplicates()
        stocks = formatted_eod[formatted_eod['INSTRUMENT'].isin(['OPT_STK','FUT_STK'])].reset_index(drop=True)
        indices = formatted_eod[~formatted_eod['INSTRUMENT'].isin(['OPT_STK','FUT_STK'])].reset_index(drop=True)
        indices = indices[indices['SYMBOL'].isin(['NIFTY','BANKNIFTY', 'MIDCPNIFTY','FINNIFTY'])].reset_index(drop=True)
        return stocks, indices

    def format_indices_rbt(idx_min,idx_eod):
        idx_min['STRIKE_PRICE'] = np.where(idx_min['STRIKE_PRICE'] == "XX","0.0",idx_min['STRIKE_PRICE'])
        idx_min['STRIKE_PRICE'] = idx_min['STRIKE_PRICE'].astype(float)
        idx_min = idx_min[['DATE', 'SYMBOL', 'EXPIRY_DATE', 'STRIKE_PRICE', 'OPTION_TYPE', 'VOLUME_IN_LOT', 'CANDLE_COUNT']]
        idx_min = idx_min.groupby(['DATE', 'SYMBOL', 'EXPIRY_DATE', 'STRIKE_PRICE', 'OPTION_TYPE']).agg(
            VOLUME_MIN=('VOLUME_IN_LOT', 'sum'),
            CANDLES_COUNT=('CANDLE_COUNT', 'count')
        ).reset_index()


        idx_eod = idx_eod[['DATE', 'SYMBOL', 'EXPIRY_DATE', 'STRIKE_PRICE', 'OPTION_TYPE','VOLUME_IN_LOT']]
        idx_eod['STRIKE_PRICE'] = np.where(idx_eod['STRIKE_PRICE'] == "XX","0.0",idx_eod['STRIKE_PRICE'])
        idx_eod['STRIKE_PRICE'] = idx_eod['STRIKE_PRICE'].astype(float)
        rbt_idx = pd.merge(idx_eod,idx_min, how="outer", left_on=['DATE', 'SYMBOL', 'EXPIRY_DATE', 'OPTION_TYPE', 'STRIKE_PRICE'],  right_on=['DATE', 'SYMBOL', 'EXPIRY_DATE', 'OPTION_TYPE', 'STRIKE_PRICE'],indicator=True)
        rbt_idx['VOLUME_DIFF'] = abs(rbt_idx['VOLUME_IN_LOT'] - rbt_idx['VOLUME_MIN'])

        rbt_idx_valid = not (rbt_idx['_merge'].isin(['left_only', 'right_only']).any() or(rbt_idx['VOLUME_DIFF'] > 0).any())
        rbt_idx_valid = "T"  if rbt_idx_valid else "F"
        
        return rbt_idx, rbt_idx_valid

    def format_stocks_rbt(stk_min,stk_eod):
        stk_min['STRIKE_PRICE'] = np.where(stk_min['STRIKE_PRICE'] == "XX","0.0",stk_min['STRIKE_PRICE'])
        stk_min['STRIKE_PRICE'] = stk_min['STRIKE_PRICE'].astype(float)
        stk_min = stk_min[['DATE', 'SYMBOL', 'EXPIRY_DATE', 'STRIKE_PRICE', 'OPTION_TYPE', 'VOLUME_IN_LOT', 'CANDLE_COUNT']]
        stk_min = stk_min.groupby(['DATE', 'SYMBOL', 'EXPIRY_DATE', 'STRIKE_PRICE', 'OPTION_TYPE']).agg(VOLUME_MIN=('VOLUME_IN_LOT', 'sum'),CANDLES_COUNT=('CANDLE_COUNT', 'count')).reset_index()
        
        stk_eod['STRIKE_PRICE'] = np.where(stk_eod['STRIKE_PRICE'] == "XX","0.0",stk_eod['STRIKE_PRICE'])
        stk_eod['STRIKE_PRICE'] = stk_eod['STRIKE_PRICE'].astype(float)
        stk_eod = stk_eod[['DATE', 'SYMBOL', 'EXPIRY_DATE', 'STRIKE_PRICE', 'OPTION_TYPE','VOLUME_IN_LOT']]
        rbt_stk = pd.merge(stk_eod,stk_min, how="outer", left_on=['DATE', 'SYMBOL', 'EXPIRY_DATE', 'OPTION_TYPE', 'STRIKE_PRICE'],  right_on=['DATE', 'SYMBOL', 'EXPIRY_DATE', 'OPTION_TYPE', 'STRIKE_PRICE'],indicator=True)
        rbt_stk['VOLUME_DIFF'] = abs(rbt_stk['VOLUME_IN_LOT'] - rbt_stk['VOLUME_MIN'])
        
        rbt_stk_valid = not(rbt_stk['_merge'].isin(['left_only', 'right_only']).any() or (rbt_stk['VOLUME_DIFF'] > 0).any())
        rbt_stk_valid = "T"  if rbt_stk_valid else "F"
        return rbt_stk, rbt_stk_valid

    def final_merge_idx(indices_merged,formatted_eod_idx):
        indices_merged['TIME'] = pd.to_datetime(indices_merged['TIME'], format="%H:%M:%S").dt.time
        indices_merged['CANDLE_COUNT'] = indices_merged['CANDLE_COUNT'].astype(str).str.zfill(3)
        final = pd.concat([indices_merged, formatted_eod_idx], ignore_index=True)
        final['DATE'] = final['DATE'].dt.strftime("%Y-%m-%d")
        final['EXPIRY_DATE'] = final['EXPIRY_DATE'].dt.strftime("%Y-%m-%d")
        final['CANDLE_COUNT'] = np.where(final['CANDLE_COUNT'] == "XX", "376", final['CANDLE_COUNT'])
        final['CANDLE_COUNT'] = final['CANDLE_COUNT'].astype(int)
        final['TICKER'] = final['INSTRUMENT'] + final['SYMBOL'] + final['EXPIRY_DATE'] + final['STRIKE_PRICE'].astype(str) + final['OPTION_TYPE']
        final = final.sort_values(['TICKER', 'CANDLE_COUNT'], ascending=[True, True])
        final.drop(columns=['TICKER', 'VOLUME'], inplace=True)
        final['CANDLE_COUNT'] = np.where(final['CANDLE_COUNT'] == 376, "XX", final['CANDLE_COUNT'])
        final['CLOSE_SH_1'] = final['CLOSE'].shift(1)
        final['CLOSE'] = np.where(final['TIME_FRAME'] == "EOD", final['CLOSE_SH_1'], final['CLOSE'])
        final['CUMMULATIVE_VOLUME'] = final['CUMMULATIVE_VOLUME'].fillna(method="ffill")
        final.drop(columns=['CLOSE_SH_1'],inplace=True)
        return final
        
    def final_merge_stk(stocks_merged,formatted_eod_stk):
        stocks_merged['TIME'] = pd.to_datetime(stocks_merged['TIME'], format="%H:%M:%S").dt.time
        stocks_merged['CANDLE_COUNT'] = stocks_merged['CANDLE_COUNT'].astype(str).str.zfill(3)
        final = pd.concat([stocks_merged, formatted_eod_stk], ignore_index=True)
        final['DATE'] = final['DATE'].dt.strftime("%Y-%m-%d")
        final['EXPIRY_DATE'] = final['EXPIRY_DATE'].dt.strftime("%Y-%m-%d")
        final['CANDLE_COUNT'] = np.where(final['CANDLE_COUNT'] == "XX", "376", final['CANDLE_COUNT'])
        final['CANDLE_COUNT'] = final['CANDLE_COUNT'].astype(int)
        final['TICKER'] = final['INSTRUMENT'] + final['SYMBOL'] + final['EXPIRY_DATE'] + final['STRIKE_PRICE'].astype(str) + final['OPTION_TYPE']
        final = final.sort_values(['TICKER', 'CANDLE_COUNT'], ascending=[True, True])
        final.drop(columns=['TICKER', 'VOLUME'], inplace=True)
        final['CANDLE_COUNT'] = np.where(final['CANDLE_COUNT'] == 376, "XX", final['CANDLE_COUNT'])
        final['CLOSE_SH_1'] = final['CLOSE'].shift(1)
        final['CLOSE'] = np.where(final['TIME_FRAME'] == "EOD", final['CLOSE_SH_1'], final['CLOSE'])
        final.drop(columns=['CLOSE_SH_1'],inplace=True)
        final['CUMMULATIVE_VOLUME'] = final['CUMMULATIVE_VOLUME'].fillna(method="ffill")
        return final

    raw = raw_path.get()

    # Check if raw folder exists
    if not os.path.exists(raw):
        messagebox.showerror("Error", "Selected folder does not exist.")
        return
    update_label_content('Raw path is valid')

    try:
        # Get the parent directory by moving one level up
        parent_directory = os.path.dirname(raw)
            
        # Create each directory separately
        formatted_min_path = os.path.join(parent_directory, "FORMATTED", "1_MIN")
        formatted_eod_path = os.path.join(parent_directory, "FORMATTED", "EOD")
        formatted_rbt_path = os.path.join(parent_directory, "FORMATTED", "RBT")
        final_merged_path = os.path.join(parent_directory, "FORMATTED", "FINAL_OUTPUT")
        decimal_errors_path = os.path.join(parent_directory, "FORMATTED", "DECIMAL_ERRORS")
        rows_errors_path = os.path.join(parent_directory, "FORMATTED", "ROWS_ERRORS")
        final_rbt_path = os.path.join(parent_directory, "FORMATTED", "FINAL_RBT")

        # Create the directories
        os.makedirs(formatted_min_path, exist_ok=True)
        os.makedirs(formatted_eod_path, exist_ok=True)
        os.makedirs(formatted_rbt_path, exist_ok=True)
        os.makedirs(final_merged_path, exist_ok=True)
        os.makedirs(decimal_errors_path, exist_ok=True)
        os.makedirs(rows_errors_path, exist_ok=True)
        os.makedirs(final_rbt_path, exist_ok=True)

        update_label_content(f"Created directory: {formatted_min_path}")
        update_label_content(f"Created directory: {formatted_eod_path}")
        update_label_content(f"Created directory: {formatted_rbt_path}")
        update_label_content(f"Created directory: {final_merged_path}")
        update_label_content(f"Created directory: {decimal_errors_path}")
        update_label_content(f"Created directory: {rows_errors_path}")

        fut_idx_reference_file = pd.read_csv(os.path.join(parent_directory, "REFERENCE_FILES", "FUT_IDX.csv"))
        fut_idx_reference_file['DATE'] = pd.to_datetime(fut_idx_reference_file['DATE'], format="%d-%m-%Y")
        fut_idx_reference_file['EXPIRY_DT'] = pd.to_datetime(fut_idx_reference_file['EXPIRY_DT'], format="%d-%m-%Y")
        fut_idx_reference_file = fut_idx_reference_file[['DATE', 'SYMBOL','GFD_EXP_DATE', 'EXPIRY_DT', 'LOT_SIZE', 'EXPIRY_MONTH']]
        
        opt_idx_reference_file = pd.read_csv(os.path.join(parent_directory, "REFERENCE_FILES", "OPT_IDX.csv")) 
        opt_idx_reference_file['DATE'] = pd.to_datetime(opt_idx_reference_file['DATE'], format="%d-%m-%Y")
        opt_idx_reference_file['EXPIRY_DT'] = pd.to_datetime(opt_idx_reference_file['EXPIRY_DT'], format="%d-%m-%Y")
        opt_idx_reference_file = opt_idx_reference_file[['DATE', 'SYMBOL','GFD_EXP_DATE', 'EXPIRY_DT', 'LOT_SIZE', 'EXPIRY_MONTH', 'EXPIRY_WEEK', 'OPTION_TYPE']]

        fut_stk_reference_file = pd.read_csv(os.path.join(parent_directory, "REFERENCE_FILES", "FUT_STK.csv")) 
        fut_stk_reference_file['DATE'] = pd.to_datetime(fut_stk_reference_file['DATE'], format="%d-%m-%Y")
        fut_stk_reference_file['EXPIRY_DT'] = pd.to_datetime(fut_stk_reference_file['EXPIRY_DT'], format="%d-%m-%Y")
        fut_stk_reference_file = fut_stk_reference_file[['DATE', 'SYMBOL','GFD_EXP_DATE', 'EXPIRY_DT', 'LOT_SIZE', 'EXPIRY_MONTH']]

        opt_stk_reference_file = pd.read_csv(os.path.join(parent_directory, "REFERENCE_FILES", "OPT_STK.csv"))
        opt_stk_reference_file['DATE'] = pd.to_datetime(opt_stk_reference_file['DATE'], format="%d-%m-%Y")
        opt_stk_reference_file['EXPIRY_DT'] = pd.to_datetime(opt_stk_reference_file['EXPIRY_DT'], format="%d-%m-%Y")
        opt_stk_reference_file = opt_stk_reference_file[['DATE', 'SYMBOL','GFD_EXP_DATE', 'EXPIRY_DT', 'LOT_SIZE', 'EXPIRY_MONTH']]


        selected_year = year_combobox.get()  # Get the selected year from the dropdown
        selected_month = month_combobox.get()  # Get the selected month from the dropdown
        valid_files = f"{selected_month}{selected_year}"

        opt_stk_reference_file_temp = opt_stk_reference_file[(opt_stk_reference_file['DATE'].dt.month == int(selected_month)) & (opt_stk_reference_file['DATE'].dt.year == int(selected_year))]
        fut_stk_reference_file_temp = fut_stk_reference_file[(fut_stk_reference_file['DATE'].dt.month == int(selected_month)) & (fut_stk_reference_file['DATE'].dt.year == int(selected_year))]
        opt_idx_reference_file_temp = opt_idx_reference_file[(opt_idx_reference_file['DATE'].dt.month == int(selected_month)) & (opt_idx_reference_file['DATE'].dt.year == int(selected_year))]
        fut_idx_reference_file_temp = fut_idx_reference_file[(fut_idx_reference_file['DATE'].dt.month == int(selected_month)) & (fut_idx_reference_file['DATE'].dt.year == int(selected_year))]

        if opt_stk_reference_file_temp.empty or fut_stk_reference_file_temp.empty or opt_idx_reference_file_temp.empty or fut_idx_reference_file_temp.empty:
            messagebox.showerror("Reference Files Error", f"No data found for the selected year and month in refernce files")

        update_label_content(f"{valid_files} Data is present in reference files..")
        unique_set = set()
        for file in os.listdir(raw):
            unique_set.add(file[-12:-4])

        for file in list(unique_set):
            if not file.endswith(valid_files):
                continue
            update_label_content(f"processing {file}")
            fno = pd.read_csv(os.path.join(raw,f"GFDLNFO_CONTRACT_{file}.csv"))
            eod = pd.read_csv(os.path.join(raw,f"GFDLNFO_CONTRACT_EOD_{file}.csv"))
            fno = clean_fno(fno)
            formatted_eod_stk, formatted_eod_idx = format_eod(eod)
            formatted_optstk_fno = format_optstk_fno(fno,file)
            formatted_futstk_fno = format_futstk_fno(fno,file)
            formatted_futidx_fno = format_futidx_fno(fno,file)
            formatted_optidx_fno = format_optidx_fno(fno,file)

            indices_merged = pd.concat([formatted_futidx_fno, formatted_optidx_fno],ignore_index=True)
            indices_merged = fill_missing_candles(indices_merged.copy())
            stocks_merged = pd.concat([formatted_futstk_fno, formatted_optstk_fno],ignore_index=True)
            stocks_merged = fill_missing_candles(stocks_merged.copy())
            
            stocks_merged_copy = copy.deepcopy(stocks_merged)
            indices_merged_copy = copy.deepcopy(indices_merged)
            formatted_eod_idx_copy = copy.deepcopy(formatted_eod_idx)
            formatted_eod_stk_copy = copy.deepcopy(formatted_eod_stk)

            # Using the deep copies in the functions
            rbt_idx, rbt_idx_valid = format_indices_rbt(indices_merged_copy, formatted_eod_idx_copy)
            rbt_stk, rbt_stk_valid = format_stocks_rbt(stocks_merged_copy, formatted_eod_stk_copy)

            if rbt_idx_valid == "T":
                final_merged_idx = final_merge_idx(indices_merged_copy,formatted_eod_idx)
                try:
                    final_merged_idx.to_csv(os.path.join(final_merged_path, f"NSE_FNO_INDICES_1M_{datetime.strptime(file, "%d%m%Y").strftime("%Y%m%d")}.csv"), index=False)
                except:
                    final_merged_idx.to_csv(os.path.join(final_merged_path, f"NSE_FNO_INDICES_1M_{file}.csv"), index=False)
                check, final_rbt_idx = final_rbt_indices(final_merged_idx)
                final_rbt_idx.to_csv(os.path.join(final_rbt_path,f"NSE_FINAL_RBT_INDICES_{file}-{check}.csv"), index=False)

            if rbt_stk_valid == "T":
                final_merged_stk = final_merge_stk(stocks_merged,formatted_eod_stk)
                try:
                    final_merged_stk.to_csv(os.path.join(final_merged_path,f"NSE_FNO_STOCKS_1M_{datetime.strptime(file, "%d%m%Y").strftime("%Y%m%d")}.csv"), index=False)
                except:
                    final_merged_stk.to_csv(os.path.join(final_merged_path,f"NSE_FNO_STOCKS_1M_{file}.csv"), index=False)
                check, final_rbt_stk = final_rbt_stocks(final_merged_stk)
                final_rbt_stk.to_csv(os.path.join(final_rbt_path,f"NSE_FINAL_RBT_STOCKS_{file}-{check}.csv"), index=False)


            formatted_eod_stk.to_csv(os.path.join(formatted_eod_path,f"NSE_FNO_EOD_STOCKS_{file}.csv"),index=False)
            formatted_eod_idx.to_csv(os.path.join(formatted_eod_path,f"NSE_FNO_EOD_INDICES_{file}.csv"),index=False)
            stocks_merged.to_csv(os.path.join(formatted_min_path,f"NSE_FNO_1_MIN_STOCKS_{file}.csv"),index=False)
            indices_merged.to_csv(os.path.join(formatted_min_path,f"NSE_FNO_1_MIN_INDICES_{file}.csv"),index=False)
            rbt_idx.to_csv(os.path.join(formatted_rbt_path,f"NSE_RBT_INDICES_{file}-{rbt_idx_valid}.csv"),index=False)
            rbt_stk.to_csv(os.path.join(formatted_rbt_path,f"NSE_RBT_STOCKS_{file}-{rbt_stk_valid}.csv"),index=False)
        messagebox.showinfo("Success", "Formatting completed successfully!")    
    except Exception as e:
        messagebox.showerror("Error", f"An error occurred: {str(e)}")

# Create main window
root = tk.Tk()
root.title("FNO FORMATTER")

# Set the minimum window size and disable resizing
root.minsize(600, 300)
root.resizable(False, False)

# Define the folder path variable
raw_path = tk.StringVar()

# Create and place widgets with padding
label = tk.Label(root, text="Select Raw Data Folder:")
label.pack(pady=(20, 10))  # Top padding: 20, Bottom padding: 10

frame = tk.Frame(root)
frame.pack(pady=(0, 20))  # Bottom padding: 20

# Entry box
entry = tk.Entry(frame, textvariable=raw_path, width=40)
entry.pack(side="left", padx=(0, 10))  # Right padding for spacing between entry and button

# Browse button
browse_button = tk.Button(frame, text="Browse", command=browse_folder)
browse_button.pack(side="left")

# Frame for Year and Month dropdowns
dropdown_frame = tk.Frame(root)
dropdown_frame.pack(pady=(10, 5))  # Top padding: 10, Bottom padding: 5

# Year dropdown
year_label = tk.Label(dropdown_frame, text="Select Year:")
year_label.pack(side="left", padx=(0, 10))  # Right padding for spacing between label and combobox

year_combobox = ttk.Combobox(dropdown_frame, values=[str(year) for year in range(2024, 2031)], width=10)
year_combobox.set("2025")  # Default selection
year_combobox.pack(side="left", padx=(0, 20))  # Right padding between the comboboxes

# Month dropdown
month_label = tk.Label(dropdown_frame, text="Select Month:")
month_label.pack(side="left", padx=(0, 10))  # Right padding for spacing between label and combobox

month_combobox = ttk.Combobox(dropdown_frame, values=[f"{month:02d}" for month in range(1, 13)], width=10)
month_combobox.set("02")  # Default selection
month_combobox.pack(side="left")

indicator_label = tk.Label(root, text="", font=("Arial", 10, "italic"))
indicator_label.pack(pady=(20, 10))
indicator_label.pack()

# Format button with margin top
format_button = tk.Button(root, text="Start Formatting", command=format_data)
format_button.pack(pady=(20, 10))  # Top padding: 20, Bottom padding: 10 (adds margin on top of the button)


# Add instructions below the buttons
info_label = tk.Label(root, text="Please avoid dragging the app while it is in the process of formatting.", font=("Arial", 10, "italic"))
info_label.pack(pady=(10, 20))  # Top padding: 10, Bottom padding: 20

# Run the GUI
root.mainloop()